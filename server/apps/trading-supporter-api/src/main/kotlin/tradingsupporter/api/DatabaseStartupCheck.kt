package tradingsupporter.api

import org.springframework.stereotype.Component
import javax.sql.DataSource

/** 시작할 때 DB에 한 번 접속해 본다. 접속되지 않으면 예외가 나서 서버가 뜨지 않는다. */
@Component
class DatabaseStartupCheck(dataSource: DataSource) {
    init {
        dataSource.connection.close()
    }
}
