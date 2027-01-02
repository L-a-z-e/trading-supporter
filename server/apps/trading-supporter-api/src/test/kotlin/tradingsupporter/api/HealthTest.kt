package tradingsupporter.api

import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc
import org.springframework.context.annotation.Import
import org.springframework.test.annotation.DirtiesContext
import org.springframework.test.web.servlet.MockMvc
import org.springframework.test.web.servlet.get
import org.testcontainers.postgresql.PostgreSQLContainer
import kotlin.test.Test

@SpringBootTest
@AutoConfigureMockMvc
@Import(MarketDatabase::class)
class HealthTest(
    @Autowired private val mockMvc: MockMvc,
    @Autowired private val postgres: PostgreSQLContainer,
) {
    @Test
    fun `DB에 접속되면 상태 확인이 UP이다`() {
        mockMvc.get("/actuator/health").andExpect {
            status { isOk() }
            jsonPath("$.status") { value("UP") }
        }
    }

    @Test
    @DirtiesContext // DB를 껐으므로 다음 시험은 새 DB와 새 앱으로 한다
    fun `떠 있는 동안 DB가 꺼지면 상태 확인이 DOWN이다`() {
        postgres.stop()

        mockMvc.get("/actuator/health").andExpect {
            status { isServiceUnavailable() }
            jsonPath("$.status") { value("DOWN") }
        }
    }
}
