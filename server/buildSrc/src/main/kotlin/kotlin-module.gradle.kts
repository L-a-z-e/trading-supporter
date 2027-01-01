import org.gradle.api.tasks.testing.logging.TestExceptionFormat

// 모든 Kotlin 모듈의 공통 설정. 모듈의 build.gradle.kts에서 id("kotlin-module")로 적용한다.
plugins {
    kotlin("jvm")
}

kotlin {
    jvmToolchain(25)
}

dependencies {
    testImplementation(kotlin("test"))
}

tasks.test {
    useJUnitPlatform()
    testLogging.exceptionFormat = TestExceptionFormat.FULL // 실패한 이유를 터미널에도 모두 보여 준다
}
