package tradingsupporter.marketdata

import com.tngtech.archunit.core.importer.ClassFileImporter
import com.tngtech.archunit.core.importer.ImportOption
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes
import kotlin.test.Test

class ModuleDependencyTest {
    @Test
    fun `시세 모듈은 허용한 패키지만 쓴다`() {
        val productionClasses = ClassFileImporter()
            .withImportOption(ImportOption.DoNotIncludeTests())
            .importPackages("tradingsupporter.marketdata")

        classes()
            .should().onlyDependOnClassesThat().resideInAnyPackage(
                "tradingsupporter.marketdata..",
                "kotlin..",
                "org.jetbrains.annotations..", // Kotlin 컴파일러가 붙이는 @NotNull, @Nullable
                "java.lang..",
                "java.math..",
                "java.time..",
                "java.util..",
            )
            .check(productionClasses)
    }
}
