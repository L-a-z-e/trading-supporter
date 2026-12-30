import java.math.BigDecimal;
import java.sql.*;
import java.time.LocalDate;
import java.util.*;

/** DB 하나에서 일봉 작업 세 가지를 잰다. 결과를 "작업,밀리초" 줄로 출력한다. run.sh가 부른다. */
public class Bench {
    static final int CHART_STOCKS = 100;
    static final int SAVE_DAYS = 5;
    static final LocalDate NEW_DAY = LocalDate.of(2035, 1, 1); // 저장 시험용 날짜. 끝나면 지운다

    static boolean postgres;
    static int stocks;

    public static void main(String[] args) throws Exception {
        postgres = args[0].equals("postgres");
        stocks = Integer.parseInt(args[1]);
        long seed = Long.parseLong(args[2]);
        String url = postgres
                ? "jdbc:postgresql://postgres/market?user=postgres&reWriteBatchedInserts=true"
                : "jdbc:mariadb://mysql/market?user=root&rewriteBatchedStatements=true";
        try (Connection db = DriverManager.getConnection(url)) {
            db.setAutoCommit(false);
            LocalDate last = lastDay(db);
            LocalDate from200 = day200(db, last);

            // 1. 차트 조회: 종목 하나의 최근 1년과 전체 일봉. 전체는 처음 읽는 종목과 방금 읽은 종목을 나눠 잰다
            int[] picked = new Random(seed).ints(1, stocks + 1).distinct().limit(CHART_STOCKS * 2).toArray();
            int[] yearIds = Arrays.copyOfRange(picked, 0, CHART_STOCKS);
            int[] ids = Arrays.copyOfRange(picked, CHART_STOCKS, CHART_STOCKS * 2);
            chart(db, yearIds[0], last.minusYears(1)); // 연결과 준비에 드는 시간을 뺀다
            for (int id : yearIds) time("chart_1year", () -> chart(db, id, last.minusYears(1)));
            for (int id : ids) time("chart_first", () -> chart(db, id, LocalDate.EPOCH));
            for (int id : ids) chart(db, id, LocalDate.EPOCH);
            for (int id : ids) time("chart_again", () -> chart(db, id, LocalDate.EPOCH));

            // 2. 최근 200일 전체 읽기: 한 번에 읽는 방법과 100종목씩 나눠 읽는 방법
            time("read200_all", () -> readAll(db, from200, last));
            time("read200_chunks", () -> readChunks(db, from200, last));

            // 3. 하루치 저장: 새로 저장하고, 같은 날을 확정값으로 덮어쓴다
            try {
                for (int i = 0; i < SAVE_DAYS; i++) {
                    LocalDate day = NEW_DAY.plusDays(i);
                    time("save_new", () -> save(db, day, 0));
                    time("save_overwrite", () -> save(db, day, 1));
                }
            } finally {
                db.rollback();
                try (var delete = db.prepareStatement("delete from daily_bars where trade_date >= ?")) {
                    delete.setObject(1, NEW_DAY);
                    delete.executeUpdate();
                }
                db.commit();
            }
        }
    }

    interface Work { long run() throws SQLException; }

    static void time(String name, Work work) throws SQLException {
        long start = System.nanoTime();
        long check = work.run();
        System.out.printf(Locale.ROOT, "%s,%.3f,%d%n", name, (System.nanoTime() - start) / 1e6, check);
    }

    static LocalDate lastDay(Connection db) throws SQLException {
        try (var rs = db.createStatement().executeQuery("select max(trade_date) from daily_bars where stock_id = 1")) {
            rs.next();
            return rs.getObject(1, LocalDate.class);
        }
    }

    static LocalDate day200(Connection db, LocalDate last) throws SQLException {
        try (var rs = db.createStatement().executeQuery(
                "select trade_date from daily_bars where stock_id = 1 order by trade_date desc limit 1 offset 199")) {
            rs.next();
            return rs.getObject(1, LocalDate.class);
        }
    }

    static final String COLUMNS = "select stock_id, trade_date, open, high, low, close, volume from daily_bars ";

    /** 모든 행의 값을 앱처럼 꺼낸다. 두 DB가 같은 결과를 줬는지 볼 수 있게 행 수와 값으로 만든 수를 돌려준다. */
    static long read(PreparedStatement query) throws SQLException {
        long check = 0;
        try (var rs = query.executeQuery()) {
            while (rs.next()) {
                LocalDate day = rs.getObject(2, LocalDate.class);
                BigDecimal sum = rs.getBigDecimal(3).add(rs.getBigDecimal(4)).add(rs.getBigDecimal(5)).add(rs.getBigDecimal(6));
                check = check * 31 + rs.getInt(1) + day.toEpochDay() + sum.unscaledValue().longValue() + rs.getLong(7);
            }
        }
        return check;
    }

    static long chart(Connection db, int id, LocalDate after) throws SQLException {
        try (var query = db.prepareStatement(COLUMNS + "where stock_id = ? and trade_date > ? order by trade_date")) {
            query.setInt(1, id);
            query.setObject(2, after);
            long check = read(query);
            db.commit();
            return check;
        }
    }

    static long readAll(Connection db, LocalDate from, LocalDate to) throws SQLException {
        try (var query = db.prepareStatement(COLUMNS + "where trade_date between ? and ? order by stock_id, trade_date")) {
            query.setFetchSize(10_000); // 200만 행을 한꺼번에 메모리에 올리지 않는다
            query.setObject(1, from);
            query.setObject(2, to);
            long check = read(query);
            db.commit();
            return check;
        }
    }

    static long readChunks(Connection db, LocalDate from, LocalDate to) throws SQLException {
        String marks = String.join(",", Collections.nCopies(100, "?"));
        long check = 0;
        try (var query = db.prepareStatement(
                COLUMNS + "where stock_id in (" + marks + ") and trade_date between ? and ? order by stock_id, trade_date")) {
            for (int first = 1; first <= stocks; first += 100) {
                for (int i = 0; i < 100; i++) query.setInt(i + 1, first + i);
                query.setObject(101, from);
                query.setObject(102, to);
                check = check * 31 + read(query);
            }
        }
        db.commit();
        return check;
    }

    static long save(Connection db, LocalDate day, int confirmed) throws SQLException {
        String sql = "insert into daily_bars values (?, ?, ?, ?, ?, ?, ?, 1, 1, " + (confirmed == 1) + ", ?) " + (postgres
                ? "on conflict (stock_id, trade_date) do update set open = excluded.open, high = excluded.high, low = excluded.low, "
                  + "close = excluded.close, volume = excluded.volume, confirmed = excluded.confirmed, received_at = excluded.received_at"
                : "on duplicate key update open = values(open), high = values(high), low = values(low), "
                  + "close = values(close), volume = values(volume), confirmed = values(confirmed), received_at = values(received_at)");
        try (var insert = db.prepareStatement(sql)) {
            for (int id = 1; id <= stocks; id++) {
                insert.setInt(1, id);
                insert.setObject(2, day);
                for (int i = 3; i <= 6; i++) insert.setBigDecimal(i, BigDecimal.valueOf(10_000 + id + confirmed));
                insert.setLong(7, 1_000_000 + id + confirmed);
                insert.setTimestamp(8, Timestamp.valueOf(day.atTime(16, 10)));
                insert.addBatch();
                if (id % 1000 == 0) insert.executeBatch();
            }
            insert.executeBatch();
        }
        db.commit();
        return stocks;
    }
}
