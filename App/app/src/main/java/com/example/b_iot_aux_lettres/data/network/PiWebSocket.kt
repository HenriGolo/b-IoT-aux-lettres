package com.example.b_iot_aux_lettres.data.network

import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import java.util.concurrent.TimeUnit

class PiWebSocket(
    private val listener: Listener
) {

    interface Listener {
        fun onConnected()
        fun onMessage(message: String)
        fun onDisconnected(reason: String)
        fun onError(error: String)
    }

    private val client = OkHttpClient.Builder()
        .connectTimeout(5, TimeUnit.SECONDS)
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .build()

    private var webSocket: WebSocket? = null

    fun connect(address: String) {
        disconnect()

        val trimmedAddress = address.trim()

        val baseUrl = when {
            trimmedAddress.startsWith("ws://") ||
                    trimmedAddress.startsWith("wss://") -> trimmedAddress

            trimmedAddress.startsWith("https://") ->
                trimmedAddress.replaceFirst("https://", "wss://")

            trimmedAddress.startsWith("http://") ->
                trimmedAddress.replaceFirst("http://", "ws://")

            else -> "ws://$trimmedAddress"
        }.trimEnd('/')

        val wsUrl = if (baseUrl.endsWith("/ws")) {
            baseUrl
        } else {
            "$baseUrl/ws"
        }

        val request = Request.Builder()
            .url(wsUrl)
            .build()

        webSocket = client.newWebSocket(request, object : WebSocketListener() {

            override fun onOpen(webSocket: WebSocket, response: Response) {
                listener.onConnected()
            }

            override fun onMessage(webSocket: WebSocket, text: String) {
                listener.onMessage(text)
            }

            override fun onClosed(
                webSocket: WebSocket,
                code: Int,
                reason: String
            ) {
                listener.onDisconnected(reason)
            }

            override fun onFailure(
                webSocket: WebSocket,
                t: Throwable,
                response: Response?
            ) {
                listener.onError(t.message ?: "WebSocket connection failed")
            }
        })
    }

    fun send(message: String): Boolean {
        return webSocket?.send(message) ?: false
    }

    fun disconnect() {
        webSocket?.close(1000, "Disconnected by client")
        webSocket = null
    }
}