/*
 * Copyright 2026 Pressgram contributors.
 *
 * SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Element-Commercial.
 * Please see LICENSE files in the repository root for full details.
 */

package io.element.android.libraries.communityregistry.impl

import dev.zacsweers.metro.AppScope
import dev.zacsweers.metro.ContributesBinding
import io.element.android.libraries.communityregistry.api.BuildConfig
import io.element.android.libraries.communityregistry.api.CheckInviteResult
import io.element.android.libraries.communityregistry.api.CommunityRegistryService
import io.element.android.libraries.communityregistry.api.CommunityServer
import io.element.android.libraries.communityregistry.api.InviteRequestResult
import io.element.android.libraries.communityregistry.api.Registration

// Until the registry is available, sign in to the configured server only.
@ContributesBinding(AppScope::class)
class LocalCommunityRegistryService : CommunityRegistryService {
    private val server = CommunityServer(
        homeserver = BuildConfig.HOMESERVER,
        name = if (BuildConfig.DEBUG) "Pressgram X" else "Pressgram",
        registration = Registration.Closed,
    )

    override suspend fun getCommunityServers() = listOf(server)

    override suspend fun getServerWhitelist() = listOf(server.homeserver)

    override suspend fun checkInvite(homeserver: String, token: String): CheckInviteResult =
        CheckInviteResult.Invalid(reason = "INVALID_INVITE")

    override suspend fun submitInviteRequest(homeserver: String, email: String, message: String): InviteRequestResult =
        InviteRequestResult.NotAccepting
}
