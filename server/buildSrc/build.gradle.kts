plugins {
    `kotlin-dsl`
}

// 여기에 적은 플러그인은 모듈에서 버전 없이 쓸 수 있다.
dependencies {
    implementation(libs.kotlin.gradle.plugin)
    implementation(libs.kotlin.spring.plugin)
    implementation(libs.spring.boot.gradle.plugin)
}
