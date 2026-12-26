package be.lab160.workout;

import android.app.Activity;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattDescriptor;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothProfile;
import android.bluetooth.le.BluetoothLeScanner;
import android.bluetooth.le.ScanCallback;
import android.bluetooth.le.ScanFilter;
import android.bluetooth.le.ScanResult;
import android.bluetooth.le.ScanSettings;
import android.content.pm.PackageManager;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelUuid;
import android.util.Log;
import java.util.Collections;
import java.util.UUID;

/** Leest de hartslag van een standaard Bluetooth-hartslagmeter (borstband, HeartCast, ...). Alles op de hoofdthread. */
class HeartRate {
    interface Listener {
        /** state: scan, on, off, notfound, nobt, fail */
        void state(String state, String name);
        void bpm(int bpm);
    }

    private static final UUID SERVICE = id(0x180D), MEASURE = id(0x2A37), CONFIG = id(0x2902);
    private static final int CHOOSE_MS = 2500, SCAN_MS = 30000, CONNECT_MS = 15000;

    private final Activity ctx;
    private final Listener out;
    private final Handler main = new Handler(Looper.getMainLooper());
    private BluetoothLeScanner scanner;
    private BluetoothGatt gatt;
    private BluetoothDevice best;
    private String bestName;
    private int bestRssi;
    private boolean active, wasOn;

    HeartRate(Activity c, Listener l) {
        ctx = c;
        out = l;
    }

    private static UUID id(int n) {
        return UUID.fromString(String.format("%08x-0000-1000-8000-00805f9b34fb", n));
    }

    void start() {
        stop();
        BluetoothAdapter a = BluetoothAdapter.getDefaultAdapter();
        if (a == null || !a.isEnabled()
            || !ctx.getPackageManager().hasSystemFeature(PackageManager.FEATURE_BLUETOOTH_LE)) {
            out.state("nobt", "");
            return;
        }
        active = true;
        wasOn = false;
        scan();
    }

    void stop() {
        active = false;
        main.removeCallbacksAndMessages(null);
        endScan();
        endGatt();
    }

    private void scan() {
        if (!active) return;
        endScan();
        endGatt();
        best = null;
        BluetoothAdapter a = BluetoothAdapter.getDefaultAdapter();
        scanner = a.isEnabled() ? a.getBluetoothLeScanner() : null;
        if (scanner == null) {
            active = false;
            out.state("nobt", "");
            return;
        }
        out.state("scan", "");
        scanner.startScan(
            Collections.singletonList(new ScanFilter.Builder().setServiceUuid(new ParcelUuid(SERVICE)).build()),
            new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(), found);
        // Viel de verbinding weg tijdens het sporten, dan blijven we zoeken.
        if (!wasOn) main.postDelayed(giveUp, SCAN_MS);
    }

    private final Runnable giveUp = new Runnable() {
        public void run() {
            stop();
            out.state("notfound", "");
        }
    };

    private final Runnable choose = new Runnable() {
        public void run() {
            if (!active || best == null) return;
            main.removeCallbacks(giveUp);
            endScan();
            main.postDelayed(retry, CONNECT_MS);
            gatt = best.connectGatt(ctx, false, link, BluetoothDevice.TRANSPORT_LE);
        }
    };

    private final Runnable retry = new Runnable() {
        public void run() {
            scan();
        }
    };

    private final ScanCallback found = new ScanCallback() {
        @Override
        public void onScanResult(int type, final ScanResult r) {
            main.post(new Runnable() {
                public void run() {
                    if (!active || scanner == null) return;
                    String n = r.getScanRecord() == null ? null : r.getScanRecord().getDeviceName();
                    Log.i("LAB160TV", "gevonden " + n + " " + r.getRssi());
                    if (best == null) main.postDelayed(choose, CHOOSE_MS);
                    if (best == null || r.getRssi() > bestRssi) { // de dichtste meter wint
                        best = r.getDevice();
                        bestRssi = r.getRssi();
                        bestName = n;
                    }
                }
            });
        }

        @Override
        public void onScanFailed(final int code) {
            main.post(new Runnable() {
                public void run() {
                    Log.i("LAB160TV", "scan mislukt " + code);
                    stop();
                    out.state("fail", "");
                }
            });
        }
    };

    private final BluetoothGattCallback link = new BluetoothGattCallback() {
        @Override
        public void onConnectionStateChange(final BluetoothGatt g, final int status, final int state) {
            main.post(new Runnable() {
                public void run() {
                    Log.i("LAB160TV", "verbinding " + state + " status " + status);
                    if (g != gatt || !active) return;
                    if (state == BluetoothProfile.STATE_CONNECTED) {
                        g.discoverServices();
                    } else if (state == BluetoothProfile.STATE_DISCONNECTED) {
                        out.state("off", "");
                        endGatt();
                        main.removeCallbacks(retry);
                        main.postDelayed(retry, 1500);
                    }
                }
            });
        }

        @Override
        public void onServicesDiscovered(BluetoothGatt g, int status) {
            BluetoothGattService s = g.getService(SERVICE);
            BluetoothGattCharacteristic c = s == null ? null : s.getCharacteristic(MEASURE);
            BluetoothGattDescriptor d = c == null ? null : c.getDescriptor(CONFIG);
            Log.i("LAB160TV", "diensten " + status + " hartslag " + (d != null));
            if (d == null) return; // na CONNECT_MS zoeken we opnieuw
            g.setCharacteristicNotification(c, true);
            d.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE);
            g.writeDescriptor(d);
        }

        @Override
        public void onCharacteristicChanged(final BluetoothGatt g, BluetoothGattCharacteristic c) {
            byte[] v = c.getValue();
            if (v == null || v.length < 2) return;
            final int bpm = (v[0] & 1) == 0 ? v[1] & 255 : v.length < 3 ? 0 : (v[1] & 255) | (v[2] & 255) << 8;
            main.post(new Runnable() {
                public void run() {
                    if (g != gatt || !active) return;
                    main.removeCallbacks(retry);
                    if (!on) {
                        on = true;
                        wasOn = true;
                        String n = bestName != null ? bestName : g.getDevice().getName();
                        out.state("on", n == null ? "" : n);
                    }
                    if (bpm > 0) out.bpm(bpm);
                }
            });
        }
    };
    private boolean on;

    private void endScan() {
        main.removeCallbacks(choose);
        main.removeCallbacks(giveUp);
        if (scanner == null) return;
        try {
            scanner.stopScan(found);
        } catch (IllegalStateException e) {
            // Bluetooth is intussen uitgezet.
        }
        scanner = null;
    }

    private void endGatt() {
        on = false;
        if (gatt == null) return;
        gatt.disconnect();
        gatt.close();
        gatt = null;
    }
}
