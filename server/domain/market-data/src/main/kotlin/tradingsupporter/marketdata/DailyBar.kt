package tradingsupporter.marketdata

import java.math.BigDecimal
import java.time.LocalDate

/** 한 종목의 하루치 시세. 거래가 없던 날은 시가, 고가, 저가가 함께 비어 있다. */
data class DailyBar(
    val tradeDate: LocalDate,
    val open: BigDecimal?,
    val high: BigDecimal?,
    val low: BigDecimal?,
    val close: BigDecimal,
    val volume: Long?, // 아직 받지 않았으면 비어 있다
) {
    init {
        val missing = listOf(open, high, low).count { it == null }
        require(missing == 0 || missing == 3) { "시가, 고가, 저가는 함께 있거나 함께 비어야 한다: $tradeDate" }
    }
}
