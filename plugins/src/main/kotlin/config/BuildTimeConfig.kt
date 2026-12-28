/*
 * Copyright (c) 2025 Element Creations Ltd.
 * Copyright 2025 New Vector Ltd.
 *
 * SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Element-Commercial.
 * Please see LICENSE files in the repository root for full details.
 */

package config

object BuildTimeConfig {
    const val APPLICATION_ID = "im.pgram.android"
    const val APPLICATION_NAME = "Pressgram"
    val METADATA_HOST_REVERSED: String? = APPLICATION_ID
    val URL_WEBSITE: String? = "https://pgram.im/apps/android"
    val URL_LOGO: String? = "https://pgram.im/pressgram-logo-blue.png"
    val URL_COPYRIGHT: String? = null
    val URL_ACCEPTABLE_USE: String? = "https://pgram.im/terms"
    val URL_PRIVACY: String? = "https://pgram.im/privacy"
    val URL_POLICY: String? = URL_PRIVACY
    val SERVICES_MAPTILER_BASE_URL: String? = null
    val SERVICES_MAPTILER_APIKEY: String? = null
    val SERVICES_MAPTILER_LIGHT_MAPID: String? = null
    val SERVICES_MAPTILER_DARK_MAPID: String? = null
    val SERVICES_POSTHOG_HOST: String? = null
    val SERVICES_POSTHOG_APIKEY: String? = null
    val SERVICES_SENTRY_DSN: String? = null
    val SERVICES_SENTRY_DSN_RUST: String? = null
    val BUG_REPORT_URL: String? = null
    val BUG_REPORT_APP_NAME: String? = null

    const val PUSH_CONFIG_INCLUDE_FIREBASE = true
    const val PUSH_CONFIG_INCLUDE_UNIFIED_PUSH = true
}
