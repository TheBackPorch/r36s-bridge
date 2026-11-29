package com.r36s.bridge;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.GestureDescription;
import android.graphics.Path;
import android.util.Log;
import android.view.accessibility.AccessibilityEvent;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.nio.ByteBuffer;
import java.util.HashMap;
import java.util.Map;

public class R36SBridgeService extends AccessibilityService {
    private static final String TAG = "R36SBridge";
    private volatile boolean running = false;
    private DatagramSocket socket;

    // Default landscape coordinates for Z Fold 7 inner screen (we will tune these to match your Dolphin layout)
    private final Map<Integer, float[]> buttonCoords = new HashMap<>();
    private final float stickCenterX = 340f;
    private final float stickCenterY = 1280f;
    private final float stickRadius = 150f;
    private float stickX = 0f;
    private float stickY = 0f;
    private long lastStickDispatch = 0L;

    @Override
    protected void onServiceConnected() {
        super.onServiceConnected();
        // R36S button IDs -> [X, Y] screen coordinates on Z Fold 7
        buttonCoords.put(0, new float[]{1860f, 1280f}); // A
        buttonCoords.put(1, new float[]{1700f, 1380f}); // B
        buttonCoords.put(2, new float[]{1960f, 1120f}); // X
        buttonCoords.put(3, new float[]{1760f, 1140f}); // Y
        buttonCoords.put(4, new float[]{220f, 240f});   // L
        buttonCoords.put(5, new float[]{1940f, 240f});  // R
        buttonCoords.put(9, new float[]{1080f, 1380f}); // Start

        running = true;
        new Thread(this::listenUdp).start();
        Log.i(TAG, "R36S Bridge Service started on UDP 5555");
    }

    private void listenUdp() {
        try {
            socket = new DatagramSocket(5555);
            byte[] buf = new byte[16];
            while (running) {
                DatagramPacket packet = new DatagramPacket(buf, buf.length);
                socket.receive(packet);
                if (packet.getLength() != 4) continue;

                ByteBuffer bb = ByteBuffer.wrap(packet.getData(), 0, 4);
                int evType = bb.get() & 0xFF;
                int number = bb.get() & 0xFF;
                short value = bb.getShort();

                if (evType == 0x01 && value == 1 && buttonCoords.containsKey(number)) {
                    float[] xy = buttonCoords.get(number);
                    tapScreen(xy[0], xy[1]);
                } else if (evType == 0x02 && (number == 0 || number == 1)) {
                    float norm = Math.max(-1f, Math.min(1f, value / 32767f));
                    if (number == 0) stickX = norm;
                    if (number == 1) stickY = norm;
                    updateStick();
                }
            }
        } catch (Exception e) {
            Log.e(TAG, "UDP listener stopped", e);
        }
    }

    private void tapScreen(float x, float y) {
        Path path = new Path();
        path.moveTo(x, y);
        GestureDescription.StrokeDescription stroke = new GestureDescription.StrokeDescription(path, 0, 35);
        dispatchGesture(new GestureDescription.Builder().addStroke(stroke).build(), null, null);
    }

    private void updateStick() {
        long now = System.currentTimeMillis();
        if (now - lastStickDispatch < 25) return; // Cap at ~40 Hz so Android's gesture queue stays smooth
        lastStickDispatch = now;

        float targetX = stickCenterX + (stickX * stickRadius);
        float targetY = stickCenterY + (stickY * stickRadius);
        Path path = new Path();
        path.moveTo(stickCenterX, stickCenterY);
        path.lineTo(targetX, targetY);
        GestureDescription.StrokeDescription stroke = new GestureDescription.StrokeDescription(path, 0, 30);
        dispatchGesture(new GestureDescription.Builder().addStroke(stroke).build(), null, null);
    }

    @Override
    public void onAccessibilityEvent(AccessibilityEvent event) {}

    @Override
    public void onInterrupt() {
        running = false;
        if (socket != null) socket.close();
    }

    @Override
    public void onDestroy() {
        running = false;
        if (socket != null) socket.close();
        super.onDestroy();
    }
}
