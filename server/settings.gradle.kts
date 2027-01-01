rootProject.name = "trading-supporter-server"

dependencyResolutionManagement {
    repositories { mavenCentral() }
}

include("domain:market-data")
include("apps:trading-supporter-api")
