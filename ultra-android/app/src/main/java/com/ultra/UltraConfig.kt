package com.ultra

/**
 * Set this to the deployed HTTPS FastAPI URL before building a release.
 * Example: https://your-service.example.com/chat
 *
 * Do not commit private tokens or API keys in this file.
 */
object UltraConfig {
    const val CHAT_ENDPOINT = "https://YOUR_DEPLOYED_ULTRA_HOST/chat"
}
