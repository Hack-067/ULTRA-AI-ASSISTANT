package com.ultra

import android.app.Activity
import android.os.Bundle
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var conversation: TextView
    private lateinit var messageInput: EditText
    private lateinit var sendButton: Button
    private val api by lazy { UltraApi(BuildConfig.API_BASE_URL) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 24, 24, 24)
        }
        val heading = TextView(this).apply {
            text = "ULTRA Assistant"
            textSize = 24f
        }
        conversation = TextView(this).apply {
            text = "Connect this app to your deployed ULTRA API to start chatting."
            textSize = 16f
            setPadding(0, 16, 0, 16)
        }
        val scroll = ScrollView(this).apply { addView(conversation) }
        messageInput = EditText(this).apply {
            hint = "Message ULTRA"
            minLines = 1
            maxLines = 4
        }
        sendButton = Button(this).apply {
            text = "Send"
            setOnClickListener { sendMessage() }
        }

        root.addView(heading)
        root.addView(scroll, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
        ))
        root.addView(messageInput)
        root.addView(sendButton)
        setContentView(root)
    }

    private fun sendMessage() {
        val message = messageInput.text.toString().trim()
        if (message.isEmpty()) {
            messageInput.error = "Enter a message"
            return
        }
        appendMessage("You", message)
        messageInput.text.clear()
        sendButton.isEnabled = false

        Thread {
            val answer = api.chat(message)
            runOnUiThread {
                appendMessage("ULTRA", answer)
                sendButton.isEnabled = true
            }
        }.start()
    }

    private fun appendMessage(sender: String, message: String) {
        conversation.text = conversation.text.toString() + "\n\n" + sender + ": " + message
    }
}
