package tradingsupporter.marketdata

import java.math.BigDecimal
import java.time.LocalDate
import kotlin.test.Test
import kotlin.test.assertFailsWith
import kotlin.test.assertNull

class DailyBarTest {
    private val date = LocalDate.of(2021, 4, 12)
    private val price = BigDecimal("100")

    @Test
    fun `거래가 없던 날은 시가, 고가, 저가가 함께 비어 있다`() {
        val bar = DailyBar(date, open = null, high = null, low = null, close = price, volume = 0)

        assertNull(bar.open)
    }

    @Test
    fun `시가, 고가, 저가 중 일부만 비어 있으면 만들 수 없다`() {
        assertFailsWith<IllegalArgumentException> {
            DailyBar(date, open = null, high = price, low = price, close = price, volume = 0)
        }
    }
}
