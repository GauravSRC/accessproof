import java.util.Properties
import java.security.MessageDigest
import java.util.zip.ZipFile

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("com.google.devtools.ksp")
}

val local = Properties().apply {
    val file = rootProject.file("local.properties")
    if (file.exists()) file.inputStream().use { load(it) }
}
val projectUrl = local.getProperty("ACCESSPROOF_SUPABASE_URL", "").trim().trimEnd('/')
val publicKey = local.getProperty("ACCESSPROOF_SUPABASE_PUBLISHABLE_KEY", "").trim()
require(projectUrl.isEmpty() || projectUrl.matches(Regex("https://[A-Za-z0-9.-]+"))) { "Use a public HTTPS Supabase project URL" }
require(publicKey.isEmpty() || publicKey.matches(Regex("sb_publishable_[A-Za-z0-9_-]+"))) { "Only Supabase publishable keys are permitted" }

android {
    namespace = "org.accessproof.mobile"
    compileSdk = 35
    defaultConfig {
        applicationId = "org.accessproof.mobile"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
        buildConfigField("String", "SUPABASE_URL", "\"$projectUrl\"")
        buildConfigField("String", "SUPABASE_PUBLISHABLE_KEY", "\"$publicKey\"")
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { buildConfig = true }
    androidResources { noCompress += "tflite" }
    testOptions.unitTests.isIncludeAndroidResources = true
}
kotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }
ksp { arg("room.schemaLocation", "$projectDir/schemas") }

val verifyModel by tasks.registering {
    val model = file("src/main/assets/efficientdet.tflite")
    inputs.file(model)
    doLast {
        val digest = MessageDigest.getInstance("SHA-256").digest(model.readBytes()).joinToString("") { "%02x".format(it) }
        check(digest == "0720bf247bd76e6594ea28fa9c6f7c5242be774818997dbbeffc4da460c723bb")
        ZipFile(model).use { zip ->
            val labels = zip.getInputStream(zip.getEntry("labels.txt")).bufferedReader().readLines()
            check(labels[1] == "bicycle" && labels[61] == "chair")
        }
    }
}
tasks.named("preBuild") { dependsOn(verifyModel) }

dependencies {
    implementation("androidx.activity:activity-ktx:1.10.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")
    implementation("androidx.camera:camera-camera2:1.4.2")
    implementation("androidx.camera:camera-lifecycle:1.4.2")
    implementation("androidx.camera:camera-core:1.4.2")
    implementation("androidx.room:room-runtime:2.7.2")
    implementation("androidx.room:room-ktx:2.7.2")
    ksp("androidx.room:room-compiler:2.7.2")
    implementation("com.google.ai.edge.litert:litert:1.4.2")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.14.1")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
}
