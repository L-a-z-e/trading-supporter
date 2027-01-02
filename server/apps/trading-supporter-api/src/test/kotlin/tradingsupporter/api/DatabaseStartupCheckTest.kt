package tradingsupporter.api

import org.springframework.boot.runApplication
import java.net.ConnectException
import kotlin.test.Test
import kotlin.test.assertFails
import kotlin.test.assertTrue

class DatabaseStartupCheckTest {
    @Test
    fun `DB에 접속되지 않으면 서버가 뜨지 않는다`() {
        val error = assertFails {
            // 1번 포트에는 DB가 없다. server.port=0은 비어 있는 포트를 쓰라는 뜻이다.
            runApplication<TradingSupporterApiApplication>(
                "--spring.datasource.url=jdbc:postgresql://127.0.0.1:1/none",
                "--server.port=0",
            )
        }

        // 다른 이유로 뜨지 않은 것이 아닌지, 예외의 원인을 끝까지 따라가 확인한다.
        val causes = generateSequence(error) { it.cause }
        assertTrue(causes.any { it is ConnectException }, error.stackTraceToString())
    }
}
