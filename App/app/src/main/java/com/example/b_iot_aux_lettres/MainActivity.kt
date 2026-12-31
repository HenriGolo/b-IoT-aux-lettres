
package com.example.b_iot_aux_lettres

import android.os.Bundle
import android.os.Handler
import android.os.Looper
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.b_iot_aux_lettres.data.network.PiWebSocket
import org.json.JSONObject
import androidx.compose.foundation.Image
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MainScreen()
        }
    }
}

@Composable
fun MainScreen() {
    // Connection
    var isConnected by remember { mutableStateOf(false) }
    var isConnecting by remember { mutableStateOf(false) }
    var piAddress by remember { mutableStateOf("") }
    var connectionMessage by remember { mutableStateOf("") }

    // Preview
    var previewImage by remember {
        mutableStateOf<android.graphics.Bitmap?>(null)
    }
    var previewText by remember {
        mutableStateOf("No image received")
    }

    val mainHandler = remember { Handler(Looper.getMainLooper()) }

    val piWebSocket = remember {
        PiWebSocket(object : PiWebSocket.Listener {

            override fun onConnected() {
                mainHandler.post {
                    isConnected = true
                    isConnecting = false
                    connectionMessage = "Connected successfully"
                }
            }

            override fun onMessage(message: String) {
                mainHandler.post {
                    try {
                        val response = JSONObject(message)

                        if (response.optBoolean("success")) {
                            val imageData = android.util.Base64.decode(
                                response.getString("image"),
                                android.util.Base64.DEFAULT
                            )

                            previewImage = android.graphics.BitmapFactory.decodeByteArray(
                                imageData, 0, imageData.size
                            )

                            previewText = response.optString("text", "")

                        } else {
                            previewText = response.optString("error", "Request failed")
                        }

                    } catch (e: Exception) {
                        previewText = "Failed to process preview"
                    }
                }
            }

            override fun onDisconnected(reason: String) {
                mainHandler.post {
                    isConnected = false
                    isConnecting = false
                    connectionMessage = "Disconnected: $reason"
                }
            }

            override fun onError(error: String) {
                mainHandler.post {
                    isConnected = false
                    isConnecting = false
                    connectionMessage = "Connection error: $error"
                }
            }
        })
    }

    DisposableEffect(piWebSocket) {
        onDispose {
            piWebSocket.disconnect()
        }
    }

    MaterialTheme {
        Scaffold(
            containerColor = Color(0xFFF5F6FA)
        ) { padding ->

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {

                // Header
                Column {
                    Text(
                        text = "B'IoT Aux Lettres",
                        fontSize = 26.sp,
                        fontWeight = FontWeight.Bold
                    )

                    Text(
                        text = "Overview",
                        color = Color.Gray,
                        fontSize = 14.sp
                    )
                }

                // Connection status
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Row(
                        modifier = Modifier.padding(16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Box(
                            modifier = Modifier
                                .size(12.dp)
                                .background(
                                    when {
                                        isConnected -> Color(0xFF4CAF50)
                                        isConnecting -> Color(0xFFFF9800)
                                        else -> Color.Red
                                    },
                                    RoundedCornerShape(50)
                                )
                        )

                        Spacer(modifier = Modifier.width(12.dp))

                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = when {
                                    isConnected -> "Connected"
                                    isConnecting -> "Connecting..."
                                    else -> "Disconnected"
                                },
                                fontWeight = FontWeight.Bold
                            )

                            Text(
                                text = if (isConnected)
                                    piAddress
                                else
                                    "No Raspberry Pi connected",
                                fontSize = 12.sp,
                                color = Color.Gray
                            )
                        }
                    }
                }

                // Device pairing
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            text = "Device pairing",
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold
                        )

                        OutlinedTextField(
                            value = piAddress,
                            onValueChange = { piAddress = it },
                            modifier = Modifier.fillMaxWidth(),
                            label = {
                                Text("Raspberry Pi IP address")
                            },
                            placeholder = {
                                Text(
                                    "192.168.1.100",
                                    color = Color.Gray
                                )
                            },
                            singleLine = true,
                            enabled = !isConnected && !isConnecting
                        )

                        Button(
                            onClick = {
                                if (isConnected) {
                                    piWebSocket.disconnect()
                                } else {
                                    isConnecting = true
                                    connectionMessage = "Connecting..."
                                    piWebSocket.connect(piAddress)
                                }
                            },
                            modifier = Modifier.fillMaxWidth(),
                            enabled = isConnected ||
                                    (!isConnecting && piAddress.isNotBlank())
                        ) {
                            Text(
                                when {
                                    isConnected -> "Disconnect"
                                    isConnecting -> "Connecting..."
                                    else -> "Connect"
                                }
                            )
                        }

                        Text(
                            text = connectionMessage,
                            fontSize = 12.sp,
                            color = if (isConnected)
                                Color(0xFF4CAF50)
                            else
                                Color.Gray
                        )
                    }
                }

                // Data display
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .weight(1f),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .padding(16.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text(
                            text = "Content preview",
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold
                        )

                        Spacer(modifier = Modifier.height(16.dp))

                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .weight(1f)
                                .background(
                                    Color(0xFFE8EAF0),
                                    RoundedCornerShape(8.dp)
                                ),
                            contentAlignment = Alignment.Center
                        ) {
                            if (previewImage != null) {
                                Image(
                                    bitmap = previewImage!!.asImageBitmap(),
                                    contentDescription = "Camera preview",
                                    modifier = Modifier.fillMaxSize(),
                                    contentScale = ContentScale.Fit
                                )
                            } else {
                                Text(
                                    text = "No image received",
                                    color = Color.Gray
                                )
                            }
                        }

                        Spacer(modifier = Modifier.height(12.dp))

                        Text(
                            text = previewText,
                            fontSize = 13.sp,
                            color = Color.Gray,
                            modifier = Modifier.fillMaxWidth()
                        )
                    }
                }

                // Refresh preview
                Button(
                    onClick = {
                        if (isConnected) {
                            val command = JSONObject()
                                .put("command", "refresh_preview")
                                .toString()

                            val sent = piWebSocket.send(command)

                            if (sent) {
                                previewText = "Updating preview..."
                            } else {
                                previewText = "Failed to send refresh request"
                            }
                        } else {
                            previewText = "Not connected to Raspberry Pi"
                        }
                    },
                    enabled = isConnected
                ) {
                    Text("Refresh Preview")
                }
            }
        }
    }
}
