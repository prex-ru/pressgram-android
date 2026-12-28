/*
 * Copyright 2026 Pressgram contributors.
 *
 * SPDX-License-Identifier: AGPL-3.0-only OR LicenseRef-Element-Commercial.
 * Please see LICENSE files in the repository root for full details.
 */

package io.element.android.libraries.communityregistry.impl

import com.google.common.truth.Truth.assertThat
import io.element.android.libraries.communityregistry.api.BuildConfig
import io.element.android.libraries.communityregistry.api.CheckInviteResult
import io.element.android.libraries.communityregistry.api.InviteRequestResult
import io.element.android.libraries.communityregistry.api.Registration
import kotlinx.coroutines.test.runTest
import org.junit.Test

class LocalCommunityRegistryServiceTest {
    private val service = LocalCommunityRegistryService()

    @Test
    fun `server matches the build type and the same exact whitelist`() = runTest {
        val host = if (BuildConfig.DEBUG) "x.pgram.im" else "pgram.im"
        val server = service.getCommunityServers().single()
        assertThat(server.homeserver).isEqualTo(host)
        assertThat(server.registration).isEqualTo(Registration.Closed)
        assertThat(service.getServerWhitelist()).containsExactly(host)
    }

    @Test
    fun `offline registry never accepts requests or validates test invitations`() = runTest {
        assertThat(service.checkInvite("newsroom.pgram.im", "newsroom-2026-VALID")).isInstanceOf(CheckInviteResult.Invalid::class.java)
        assertThat(service.submitInviteRequest(BuildConfig.HOMESERVER, "user@example.org", "test")).isEqualTo(InviteRequestResult.NotAccepting)
    }
}
