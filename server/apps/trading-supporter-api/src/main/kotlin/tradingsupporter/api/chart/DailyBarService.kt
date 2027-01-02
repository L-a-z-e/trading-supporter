package tradingsupporter.api.chart

import org.springframework.stereotype.Service
import tradingsupporter.marketdata.DailyBar

@Service
class DailyBarService(private val dailyBarRepository: DailyBarRepository) {
    /** 종목의 전체 일봉. 종목이 없으면 null이다. */
    fun findDailyBars(marketCode: String, code: String): DailyBarsResponse? {
        val instrument = dailyBarRepository.findInstrument(marketCode, code) ?: return null
        return DailyBarsResponse(instrument.name, instrument.currency, dailyBarRepository.findDailyBars(instrument.id))
    }
}

data class DailyBarsResponse(val name: String, val currency: String, val bars: List<DailyBar>)
