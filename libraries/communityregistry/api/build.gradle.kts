import extension.buildConfigFieldStr

/*
 * Copyright 2026 Pressgram contributors.
 *
 * SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Element-Commercial.
 * Please see LICENSE files in the repository root for full details.
 */
plugins {
    id("io.element.android-library")
}

android {
    namespace = "io.element.android.libraries.communityregistry.api"
    buildFeatures {
        buildConfig = true
    }
    defaultConfig {
        buildConfigFieldStr("HOMESERVER", "pgram.im")
    }
    buildTypes {
        getByName("debug") {
            buildConfigFieldStr("HOMESERVER", "x.pgram.im")
        }
    }
}
