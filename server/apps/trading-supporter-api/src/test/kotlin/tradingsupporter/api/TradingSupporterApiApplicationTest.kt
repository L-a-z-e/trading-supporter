package tradingsupporter.api

import org.springframework.boot.test.context.SpringBootTest
import org.springframework.context.annotation.Import
import kotlin.test.Test

@SpringBootTest
@Import(MarketDatabase::class)
class TradingSupporterApiApplicationTest {
    @Test
    fun `화면 API가 설정을 읽고 시작된다`() {
    }
}
