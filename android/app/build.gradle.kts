plugins {
    id("com.android.application")
}

import java.util.Properties
import java.net.URI
import org.gradle.api.tasks.compile.JavaCompile

val localProperties = Properties()
val localPropertiesFile = rootProject.file("local.properties")
if (localPropertiesFile.exists()) {
    localPropertiesFile.inputStream().use { localProperties.load(it) }
}
val debugApiBaseUrl = (
    providers.gradleProperty("TUNTAS_API_BASE_URL").orNull
        ?: providers.environmentVariable("TUNTAS_API_BASE_URL").orNull
        ?: localProperties.getProperty("TUNTAS_API_BASE_URL")
        ?: ""
    ).trim()
val productionApiBaseUrl = (
    providers.gradleProperty("FORMYJOB_PRODUCTION_API_BASE_URL").orNull
        ?: providers.environmentVariable("FORMYJOB_PRODUCTION_API_BASE_URL").orNull
        ?: localProperties.getProperty("FORMYJOB_PRODUCTION_API_BASE_URL")
        ?: ""
    ).trim()
val stagingDebugBuild = providers.gradleProperty("tuntasStagingBuild")
    .map { it.toBoolean() }
    .getOrElse(false)

val releaseSigningEnvironment = mapOf(
    "ANDROID_KEYSTORE_FILE" to providers.environmentVariable("ANDROID_KEYSTORE_FILE").orNull,
    "ANDROID_KEYSTORE_PASSWORD" to providers.environmentVariable("ANDROID_KEYSTORE_PASSWORD").orNull,
    "ANDROID_KEY_ALIAS" to providers.environmentVariable("ANDROID_KEY_ALIAS").orNull,
    "ANDROID_KEY_PASSWORD" to providers.environmentVariable("ANDROID_KEY_PASSWORD").orNull
)
val missingReleaseSigningEnvironment = releaseSigningEnvironment
    .filterValues { it.isNullOrBlank() }
    .keys
    .toList()
val releaseKeystoreFile = releaseSigningEnvironment["ANDROID_KEYSTORE_FILE"]?.trim()

if (productionApiBaseUrl.isNotEmpty()
    && !productionApiBaseUrl.startsWith("https://", ignoreCase = true)) {
    throw GradleException("FORMYJOB_PRODUCTION_API_BASE_URL must use HTTPS.")
}
if (stagingDebugBuild) {
    val stagingUri = runCatching { URI(debugApiBaseUrl) }.getOrNull()
    val stagingHost = stagingUri?.host
    val isIpAddress = stagingHost?.matches(Regex("""(?:\d{1,3}\.){3}\d{1,3}""")) == true
        || stagingHost?.contains(':') == true
    val isLocalHost = stagingHost?.equals("localhost", ignoreCase = true) == true
        || stagingHost?.endsWith(".localhost", ignoreCase = true) == true
        || stagingHost?.endsWith(".local", ignoreCase = true) == true
        || stagingHost?.endsWith(".internal", ignoreCase = true) == true
    if (!"https".equals(stagingUri?.scheme, ignoreCase = true)
        || stagingHost.isNullOrBlank()
        || isIpAddress
        || isLocalHost) {
        throw GradleException(
            "Staging debug builds require an HTTPS API hostname; local and IP endpoints are forbidden."
        )
    }
}
val includeSyncRuntimeAcceptance = providers.gradleProperty("includeSyncRuntimeAcceptance")
    .map { it.toBoolean() }
    .getOrElse(false)
val runtimeIsolationPreflightOnly = providers.gradleProperty("runtimeIsolationPreflightOnly")
    .map { it.toBoolean() }
    .getOrElse(false)
val physicalRuntimePreflightOnly = providers.gradleProperty("physicalRuntimePreflightOnly")
    .map { it.toBoolean() }
    .getOrElse(false)
val syncRuntimeHarnessTestBuild = providers.gradleProperty("syncRuntimeHarnessTestBuild")
    .map { it.toBoolean() }
    .getOrElse(false)
val runtimeIsolationPreflightClass =
    "id.mfahmifauzy.formyjob.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest"
val physicalRuntimePreflightClass =
    "id.mfahmifauzy.formyjob.data.sync.SyncRuntimePhysicalIsolationPreflightInstrumentedTest"
val syncRuntimeHarnessIsolationClass =
    "id.mfahmifauzy.formyjob.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest"

if ((runtimeIsolationPreflightOnly || physicalRuntimePreflightOnly)
    && !includeSyncRuntimeAcceptance) {
    throw GradleException(
        "A runtime preflight filter requires -PincludeSyncRuntimeAcceptance=true."
    )
}
if (runtimeIsolationPreflightOnly && physicalRuntimePreflightOnly) {
    throw GradleException(
        "Select either the managed or physical runtime preflight, not both."
    )
}
if (syncRuntimeHarnessTestBuild
    && (runtimeIsolationPreflightOnly || physicalRuntimePreflightOnly)) {
    throw GradleException(
        "The sync runtime harness test build cannot be combined with another runtime preflight."
    )
}

android {
    namespace = "id.mfahmifauzy.formyjob"
    compileSdk = 37

    defaultConfig {
        applicationId = "id.mfahmifauzy.formyjob"
        minSdk = 24
        targetSdk = 37
        versionCode = 2
        versionName = "1.0.1"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        if (physicalRuntimePreflightOnly) {
            testInstrumentationRunnerArguments["class"] = physicalRuntimePreflightClass
            logger.lifecycle(
                "Physical runtime instrumentation class filter: $physicalRuntimePreflightClass"
            )
        } else if (runtimeIsolationPreflightOnly) {
            testInstrumentationRunnerArguments["class"] = runtimeIsolationPreflightClass
            logger.lifecycle(
                "Runtime instrumentation class filter: $runtimeIsolationPreflightClass"
            )
        }
        if (syncRuntimeHarnessTestBuild) {
            testInstrumentationRunnerArguments["class"] = syncRuntimeHarnessIsolationClass
            logger.lifecycle(
                "Sync runtime harness instrumentation class filter: "
                    + syncRuntimeHarnessIsolationClass
            )
        }
        buildConfigField("String", "API_BASE_URL", "\"$debugApiBaseUrl\"")
        manifestPlaceholders["usesCleartextTraffic"] = "false"
        javaCompileOptions {
            annotationProcessorOptions {
                argument("room.schemaLocation", "$projectDir/schemas")
            }
        }
    }

    signingConfigs {
        create("release") {
            releaseKeystoreFile?.takeIf { it.isNotEmpty() }?.let { storeFile = file(it) }
            storePassword = releaseSigningEnvironment["ANDROID_KEYSTORE_PASSWORD"]
            keyAlias = releaseSigningEnvironment["ANDROID_KEY_ALIAS"]
            keyPassword = releaseSigningEnvironment["ANDROID_KEY_PASSWORD"]
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
            buildConfigField("String", "API_BASE_URL", "\"$debugApiBaseUrl\"")
            manifestPlaceholders["usesCleartextTraffic"] = (!stagingDebugBuild).toString()
        }
        release {
            signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = false
            buildConfigField("String", "API_BASE_URL", "\"$productionApiBaseUrl\"")
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
        create("syncRuntimeHarness") {
            initWith(getByName("debug"))
            applicationIdSuffix = ".syncruntimeharness"
            isDebuggable = true
            signingConfig = signingConfigs.getByName("debug")
            manifestPlaceholders["usesCleartextTraffic"] = "true"
            matchingFallbacks.add("debug")
        }
    }

    if (syncRuntimeHarnessTestBuild) {
        testBuildType = "syncRuntimeHarness"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }

    buildFeatures {
        buildConfig = true
    }

    testOptions {
        managedDevices {
            localDevices {
                create("tuntasManagedRuntime021A1") {
                    device = "Pixel 2"
                    apiLevel = 37
                    systemImageSource = "google"
                }
            }
        }
    }
}

tasks.configureEach {
    if (name == "preReleaseBuild") {
        doFirst {
            if (missingReleaseSigningEnvironment.isNotEmpty()) {
                throw GradleException(
                    "Release signing is not configured. Set environment variables: " +
                        missingReleaseSigningEnvironment.joinToString(", ") +
                        ". Do not use the debug keystore for release builds."
                )
            }
            val keystoreFile = releaseKeystoreFile?.let { file(it) }
            if (keystoreFile == null || !keystoreFile.isFile) {
                throw GradleException(
                    "Release signing is not configured: ANDROID_KEYSTORE_FILE " +
                        "does not point to an existing keystore file."
                )
            }
            if (productionApiBaseUrl.isBlank()) {
                throw GradleException(
                    "Set FORMYJOB_PRODUCTION_API_BASE_URL to an HTTPS endpoint before building release."
                )
            }
        }
    }
}

tasks.withType<JavaCompile>().configureEach {
    // Preserve the historical id.mfahmifauzy.tuntas sources on disk, but do not
    // compile them: they import the old tuntas.R/BuildConfig and cannot compile
    // under the id.mfahmifauzy.formyjob namespace. The active FormyJob package is
    // a complete duplicate, so excluding the legacy trees removes no feature.
    exclude("**/id/mfahmifauzy/tuntas/**")
    if (!includeSyncRuntimeAcceptance
        && name.contains("AndroidTestJavaWithJavac")) {
        exclude("**/SyncWorkerLeaseRecoveryInstrumentedTest.java")
        exclude("**/SyncRuntimeHarnessIsolationPreflightInstrumentedTest.java")
        exclude("**/SyncRuntimeIsolationPreflightInstrumentedTest.java")
        exclude("**/SyncRuntimePhysicalIsolationPreflightInstrumentedTest.java")
    }
}

dependencies {
    implementation("androidx.core:core:1.16.0")
    implementation("androidx.appcompat:appcompat:1.7.1")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.constraintlayout:constraintlayout:2.2.1")
    implementation("androidx.fragment:fragment:1.8.9")
    implementation("androidx.activity:activity:1.10.1")
    implementation("androidx.recyclerview:recyclerview:1.4.0")
    implementation("androidx.swiperefreshlayout:swiperefreshlayout:1.2.0")
    implementation("androidx.lifecycle:lifecycle-livedata:2.9.4")
    implementation("androidx.lifecycle:lifecycle-viewmodel:2.9.4")
    implementation("androidx.room:room-runtime:2.8.1")
    implementation("androidx.work:work-runtime:2.10.5")
    annotationProcessor("androidx.room:room-compiler:2.8.1")
    implementation("androidx.security:security-crypto:1.1.0-alpha06")
    implementation("com.squareup.retrofit2:retrofit:3.0.0")
    implementation("com.squareup.retrofit2:converter-gson:3.0.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.squareup.okhttp3:logging-interceptor:4.12.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("com.squareup.okhttp3:mockwebserver:4.12.0")
    androidTestImplementation("androidx.test.ext:junit:1.3.0")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.7.0")
    androidTestImplementation("androidx.room:room-testing:2.8.1")
    androidTestImplementation("androidx.work:work-testing:2.10.5")
    androidTestImplementation("com.squareup.okhttp3:mockwebserver:4.12.0")
}
