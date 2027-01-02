package tradingsupporter.api.chart

import org.springframework.http.HttpStatus
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.PathVariable
import org.springframework.web.bind.annotation.RestController
import org.springframework.web.server.ResponseStatusException

@RestController
class DailyBarController(private val dailyBarService: DailyBarService) {
    @GetMapping("/api/instruments/{marketCode}/{code}/daily-bars")
    fun dailyBars(@PathVariable marketCode: String, @PathVariable code: String): DailyBarsResponse =
        dailyBarService.findDailyBars(marketCode, code)
            ?: throw ResponseStatusException(HttpStatus.NOT_FOUND)
}
