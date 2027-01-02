import org.springframework.boot.gradle.plugin.SpringBootPlugin

plugins {
    id("kotlin-module")
    kotlin("plugin.spring")
    id("org.springframework.boot")
}

dependencies {
    implementation(project(":domain:market-data"))

    implementation(platform(SpringBootPlugin.BOM_COORDINATES))
    implementation("org.springframework.boot:spring-boot-starter-webmvc")
    implementation("org.springframework.boot:spring-boot-starter-jdbc")
    implementation("org.springframework.boot:spring-boot-starter-actuator") // 상태 확인 주소 /actuator/health
    runtimeOnly("org.postgresql:postgresql")

    implementation(libs.springdoc)
    // 이것이 있어야 Kotlin의 ?가 API 명세에 「비어 있을 수 있음」으로 나온다.
    runtimeOnly("tools.jackson.module:jackson-module-kotlin")

    testImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")
    testImplementation("org.testcontainers:testcontainers-postgresql")
}

tasks.test {
    // 시험이 이 폴더의 SQL로 표를 만든다. SQL이 바뀌면 시험을 다시 돌린다.
    inputs.dir(rootDir.resolve("../database/trading-supporter-market"))
}
