package tradingsupporter.api.chart

import org.springframework.jdbc.core.simple.JdbcClient
import org.springframework.stereotype.Repository
import tradingsupporter.marketdata.DailyBar
import java.time.LocalDate

@Repository
class DailyBarRepository(private val jdbcClient: JdbcClient) {
    fun findInstrument(marketCode: String, code: String): ChartInstrument? =
        jdbcClient.sql(
            """
            select id, name, currency
            from instruments
            where market_code = :marketCode and code = :code
            """,
        )
            .param("marketCode", marketCode)
            .param("code", code)
            .query { row, _ -> ChartInstrument(row.getInt("id"), row.getString("name"), row.getString("currency")) }
            .optional()
            .orElse(null)

    /** 오래된 날부터 준다. */
    fun findDailyBars(instrumentId: Int): List<DailyBar> =
        jdbcClient.sql(
            """
            select trade_date, open, high, low, close, volume
            from daily_bars
            where instrument_id = :instrumentId
            order by trade_date
            """,
        )
            .param("instrumentId", instrumentId)
            .query { row, _ ->
                DailyBar(
                    tradeDate = row.getObject("trade_date", LocalDate::class.java),
                    open = row.getBigDecimal("open"),
                    high = row.getBigDecimal("high"),
                    low = row.getBigDecimal("low"),
                    close = row.getBigDecimal("close"),
                    volume = row.getObject("volume", Long::class.javaObjectType), // getLong은 빈 값을 0으로 준다
                )
            }
            .list()
}

data class ChartInstrument(val id: Int, val name: String, val currency: String)
