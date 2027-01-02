package tradingsupporter.api

import org.springframework.boot.test.context.TestConfiguration
import org.springframework.context.annotation.Bean
import org.springframework.test.context.DynamicPropertyRegistrar
import org.testcontainers.postgresql.PostgreSQLContainer
import java.io.File
import java.sql.DriverManager

/** 시험용 임시 시세 DB. 실제 표(database/의 SQL)를 만들고, 앱은 읽기만 되는 화면 API 계정으로 접속한다. */
@TestConfiguration(proxyBeanMethods = false)
class MarketDatabase {
    @Bean
    fun postgres(): PostgreSQLContainer {
        val postgres = PostgreSQLContainer("postgres:19.0")
        postgres.start()
        postgres.executeAsAdmin("create role market_data_collector")
        postgres.executeAsAdmin("create role trading_supporter_api login password 'test'")
        File("../../../database/trading-supporter-market").listFiles { file -> file.extension == "sql" }!!
            .sortedBy { it.name.substringBefore("__").removePrefix("V").toInt() }
            .forEach { postgres.executeAsAdmin(it.readText()) }
        return postgres
    }

    /** application.yaml의 개발용 DB 대신 임시 DB에 접속하게 한다. */
    @Bean
    fun marketDatabaseProperties(postgres: PostgreSQLContainer) = DynamicPropertyRegistrar { registry ->
        registry.add("spring.datasource.url") { postgres.jdbcUrl }
        registry.add("spring.datasource.username") { "trading_supporter_api" }
        registry.add("spring.datasource.password") { "test" }
    }
}

fun PostgreSQLContainer.executeAsAdmin(sql: String) {
    DriverManager.getConnection(jdbcUrl, username, password).use { connection ->
        connection.createStatement().use { it.execute(sql) }
    }
}
