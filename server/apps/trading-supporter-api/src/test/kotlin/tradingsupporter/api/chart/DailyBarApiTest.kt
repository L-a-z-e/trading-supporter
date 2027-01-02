package tradingsupporter.api.chart

import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc
import org.springframework.context.annotation.Import
import org.springframework.test.json.JsonCompareMode
import org.springframework.test.web.servlet.MockMvc
import org.springframework.test.web.servlet.get
import org.testcontainers.postgresql.PostgreSQLContainer
import tradingsupporter.api.MarketDatabase
import tradingsupporter.api.executeAsAdmin
import kotlin.test.BeforeTest
import kotlin.test.Test

@SpringBootTest
@AutoConfigureMockMvc
@Import(MarketDatabase::class)
class DailyBarApiTest(
    @Autowired private val mockMvc: MockMvc,
    @Autowired private val postgres: PostgreSQLContainer,
) {
    @BeforeTest
    fun `종목 셋과 일봉을 넣는다`() {
        postgres.executeAsAdmin(
            """
            truncate instruments restart identity cascade;
            insert into instruments (market_code, code, name, kind, currency) values
                ('KOSPI',  '000000', '시험 종목',        'STOCK', 'KRW'),
                ('KOSDAQ', '000000', '코드가 같은 종목', 'STOCK', 'KRW'),
                ('KOSPI',  '000001', '일봉이 없는 종목', 'STOCK', 'KRW');
            insert into daily_bars (instrument_id, trade_date, open, high, low, close, volume,
                                    price_source, volume_source, confirmed, received_at) values
                (1, '2026-01-07', 106,  108,  104,  107,   null, 'TEST', null,   false, now()),
                (1, '2026-01-05', 100,  110,  90,   105.5, 1000, 'TEST', 'TEST', false, now()),
                (1, '2026-01-06', null, null, null, 105.5, 0,    'TEST', 'TEST', false, now()),
                (2, '2026-01-05', 200,  200,  200,  200,   1,    'TEST', 'TEST', false, now());
            """,
        )
    }

    @Test
    fun `그 종목의 일봉을 오래된 날부터 주고, 빈 값은 null로 준다`() {
        mockMvc.get("/api/instruments/KOSPI/000000/daily-bars").andExpect {
            status { isOk() }
            content {
                json(
                    """
                    {"name": "시험 종목", "currency": "KRW", "bars": [
                      {"tradeDate": "2026-01-05", "open": 100, "high": 110, "low": 90, "close": 105.5, "volume": 1000},
                      {"tradeDate": "2026-01-06", "open": null, "high": null, "low": null, "close": 105.5, "volume": 0},
                      {"tradeDate": "2026-01-07", "open": 106, "high": 108, "low": 104, "close": 107, "volume": null}
                    ]}
                    """,
                    JsonCompareMode.STRICT, // 순서와 칸이 모두 같아야 한다
                )
            }
        }
    }

    @Test
    fun `일봉이 없는 종목은 빈 목록을 준다`() {
        mockMvc.get("/api/instruments/KOSPI/000001/daily-bars").andExpect {
            status { isOk() }
            jsonPath("$.bars.length()") { value(0) }
        }
    }

    @Test
    fun `없는 종목은 404다`() {
        mockMvc.get("/api/instruments/KOSPI/999999/daily-bars").andExpect { status { isNotFound() } }
    }

    @Test
    fun `명세에 시가는 비어 있을 수 있고 종가는 항상 있다고 나온다`() {
        mockMvc.get("/v3/api-docs").andExpect {
            status { isOk() }
            content {
                // 적은 칸만 비교한다
                json(
                    """
                    {"components": {"schemas": {"DailyBar": {
                      "properties": {"open": {"type": ["number", "null"]}, "close": {"type": "number"}},
                      "required": ["tradeDate", "close"]
                    }}}}
                    """,
                )
            }
        }
    }
}
