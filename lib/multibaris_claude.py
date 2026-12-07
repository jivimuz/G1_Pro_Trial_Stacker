# Repositori: jivimuz/G1_Pro_Trial_Stacker
# -*- coding: utf-8 -*-
"""Jembatan Frida & BillingClient untuk aplikasi Claude (com.anthropic.claude).

Menyusun parameter penagihan Billing 9.1.0 dan memunculkan kasir Play untuk langganan Claude.
"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

STAGE_INITIAL = "initial"
DEFAULT_STATE_PATH = "multiline-claude-report/claude-state.json"
DEFAULT_BILLING_MODULE = "/data/local/tmp/modul_910.apk"
DEFAULT_BILLING_MODULE_SOURCE = str(
    Path(__file__).resolve().parent / "modules" / "modul_910.apk"
)

CLAUDE_SKUS = [
    "claude.pro.monthly", "claude.pro.annual", "claude.subscription",
    "com.anthropic.claude.pro", "com.anthropic.claude.monthly",
]


class OfferSelectionError(ValueError):
    """Tidak ada Penawaran (Offer) Claude yang memenuhi kondisi."""


class StateError(RuntimeError):
    """Status pesanan atau alur perangkat Claude tidak memenuhi syarat."""


class UserAborted(RuntimeError):
    """Pengguna tidak mengonfirmasi hasil kasir Claude."""


FRIDA_JS = r'''// Claude Billing 9.1.0 Injeksi & Penagihan
var dexLoader = null, ctxRef = null, clientRef = null;
var pdMap = {}, billingReady = false, pending = [];
function L(value) { Java.classFactory.loader = value; }
function S(value) { send(value); }

function getActivity() {
  L(null);
  try {
    var AT = Java.use("android.app.ActivityThread");
    var Activity = Java.use("android.app.Activity");
    var activities = AT.currentActivityThread().mActivities.value;
    var iterator = activities.values().iterator();
    while (iterator.hasNext()) {
      var record = iterator.next();
      var field = record.getClass().getDeclaredField("activity");
      field.setAccessible(true);
      var activity = Java.cast(field.get(record), Activity);
      if (!activity.isFinishing() && !activity.isDestroyed()) return activity;
    }
  } catch (e) { S({ev: "error", where: "getActivity", message: String(e)}); }
  return null;
}

function queryProducts(products) {
  L(dexLoader);
  var Product = Java.use("com.android.billingclient.api.QueryProductDetailsParams$Product");
  var Params = Java.use("com.android.billingclient.api.QueryProductDetailsParams");
  var Listener = Java.use("com.android.billingclient.api.ProductDetailsResponseListener");
  var callback = Java.registerClass({
    name: "pa.QC" + Date.now(), implements: [Listener], methods: {
      onProductDetailsResponse: function(result, detailsOrResult, maybeList) {
        try {
          L(dexLoader);
          var list = maybeList || (detailsOrResult && detailsOrResult.getProductDetailsList
            ? detailsOrResult.getProductDetailsList() : detailsOrResult);
          var code = result.getResponseCode();
          if (code !== 0) {
            S({ev: "error", where: "queryProducts", code: code,
               message: String(result.getDebugMessage() || "")});
            return;
          }
          var PD = Java.use("com.android.billingclient.api.ProductDetails");
          var Offer = Java.use("com.android.billingclient.api.ProductDetails$SubscriptionOfferDetails");
          var Phase = Java.use("com.android.billingclient.api.ProductDetails$PricingPhase");
          var rows = [];
          pdMap = {};
          for (var i = 0; list && i < list.size(); i++) {
            var pd = Java.cast(list.get(i), PD);
            var productId = String(pd.getProductId());
            pdMap[productId] = pd;
            var offers = pd.getSubscriptionOfferDetails();
            if (!offers) continue;
            for (var j = 0; j < offers.size(); j++) {
              var offer = Java.cast(offers.get(j), Offer);
              var phaseList = offer.getPricingPhases().getPricingPhaseList();
              var phases = [];
              for (var k = 0; k < phaseList.size(); k++) {
                var phase = Java.cast(phaseList.get(k), Phase);
                phases.push({
                  micros: String(phase.getPriceAmountMicros()),
                  period: String(phase.getBillingPeriod()),
                  cycles: phase.getBillingCycleCount(),
                  formatted: String(phase.getFormattedPrice())
                });
              }
              rows.push({
                product: productId,
                id: String(offer.getOfferId()),
                token: String(offer.getOfferToken()),
                title: String(pd.getTitle()),
                phases: phases
              });
            }
          }
          S({ev: "offers", rows: rows});
        } catch (e) { S({ev: "error", where: "onProductDetails", message: String(e)}); }
      }
    }
  });
  var requested = Java.use("java.util.ArrayList").$new();
  for (var i = 0; i < products.length; i++) {
    requested.add(Product.newBuilder().setProductId(products[i]).setProductType("subs").build());
  }
  clientRef.queryProductDetailsAsync(Params.newBuilder().setProductList(requested).build(), callback.$new());
}

function launch(message) {
  S({ev: "launch_stage", detail: "begin"});
  L(dexLoader);
  var PDP = Java.use("com.android.billingclient.api.BillingFlowParams$ProductDetailsParams");
  var BFP = Java.use("com.android.billingclient.api.BillingFlowParams");
  var list = Java.use("java.util.ArrayList").$new();
  for (var i = 0; i < message.items.length; i++) {
    var item = message.items[i];
    var pd = pdMap[item.product];
    if (!pd) throw new Error("ProductDetails belum dimuat：" + item.product);
    var builder = PDP.newBuilder().setProductDetails(pd);
    if (item.offerToken) builder = builder.setOfferToken(item.offerToken);
    list.add(builder.build());
  }
  var flow = BFP.newBuilder().setProductDetailsParamsList(list);
  S({ev: "launch_stage", detail: "params_built", items: message.items.length});
  var params = flow.build();
  var activity = getActivity();
  if (!activity) { S({ev: "error", where: "launch", message: "Tidak ada Aktivitas Claude yang tersedia"}); return; }
  L(null);
  var Handler = Java.use("android.os.Handler"), Looper = Java.use("android.os.Looper");
  var Runnable = Java.use("java.lang.Runnable");
  var runner = Java.registerClass({
    name: "pa.RC" + Date.now(), implements: [Runnable], methods: {
      run: function() {
        try {
          L(dexLoader);
          var Activity = Java.use("android.app.Activity");
          var result = clientRef.launchBillingFlow(Java.cast(activity, Activity), params);
          S({ev: "launched", stage: message.stage, code: result.getResponseCode(),
             message: String(result.getDebugMessage() || "")});
        } catch (e) { S({ev: "error", where: "launchBillingFlow", message: String(e)}); }
      }
    }
  });
  Handler.$new(Looper.getMainLooper()).post(runner.$new());
}

function handle(message) {
  try {
    if (message.action === "query") queryProducts(message.products || []);
    else if (message.action === "launch") launch(message);
  } catch (e) { S({ev: "error", where: String(message.action || "command"), message: String(e)}); }
}

function commandHandler(message) {
  if (!billingReady) pending.push(message);
  else handle(message);
  recv("command", commandHandler);
}
recv("command", commandHandler);

function boot() {
  Java.perform(function() {
    try {
      L(null);
      ctxRef = Java.use("android.app.ActivityThread").currentApplication().getApplicationContext();
      var Dex = Java.use("dalvik.system.DexClassLoader");
      dexLoader = Dex.$new("/data/local/tmp/modul_910.apk",
        ctxRef.getCodeCacheDir().getAbsolutePath(), null, ctxRef.getClassLoader());
      L(dexLoader);
      var BillingClient = Java.use("com.android.billingclient.api.BillingClient");
      var PurchaseListener = Java.use("com.android.billingclient.api.PurchasesUpdatedListener");
      var listener = Java.registerClass({
        name: "pa.LC" + Date.now(), implements: [PurchaseListener], methods: {
          onPurchasesUpdated: function(result, purchases) {
            S({ev: "purchase_cb", code: result.getResponseCode(),
               message: String(result.getDebugMessage() || "")});
          }
        }
      });
      var builder = BillingClient.newBuilder(ctxRef).setListener(listener.$new());
      try {
        var Pending = Java.use("com.android.billingclient.api.PendingPurchasesParams");
        builder.enablePendingPurchases(Pending.newBuilder().enableOneTimeProducts().build());
      } catch (_) {
        try { builder.enablePendingPurchases(); } catch (_) {}
      }
      clientRef = builder.build();
      var StateListener = Java.use("com.android.billingclient.api.BillingClientStateListener");
      var stateListener = Java.registerClass({
        name: "pa.SC" + Date.now(), implements: [StateListener], methods: {
          onBillingSetupFinished: function(result) {
            var code = result.getResponseCode();
            if (code !== 0) {
              S({ev: "error", where: "billingSetup", code: code,
                 message: String(result.getDebugMessage() || "")});
              return;
            }
            billingReady = true;
            S({ev: "ready"});
            for (var i = 0; i < pending.length; i++) handle(pending[i]);
            pending = [];
          },
          onBillingServiceDisconnected: function() { billingReady = false; S({ev: "disconnected"}); }
        }
      });
      clientRef.startConnection(stateListener.$new());
    } catch (e) { S({ev: "error", where: "boot", message: String(e)}); }
  });
}

var tries = 0;
var timer = setInterval(function() {
  try {
    L(null);
    var app = Java.use("android.app.ActivityThread").currentApplication();
    tries++;
    if (app || tries > 10) { clearInterval(timer); boot(); }
  } catch (_) {
    tries++;
    if (tries > 10) { clearInterval(timer); boot(); }
  }
}, 400);
setInterval(function() {}, 1000);
'''


def ensure_billing_module(device_module, remote_path, local_source):
    if not local_source:
        raise StateError("APK lokal Billing 9.1.0 wajib disediakan")
    source = Path(local_source)
    if not source.is_file():
        raise StateError("Berkas lokal modul Billing tidak ditemukan：%s" % source)
    device_module.sh("push", str(source), remote_path, timeout=120, check=True)


class ClaudeFridaBridge:
    def __init__(self, timeout=90, frida_port=27042, billing_module=DEFAULT_BILLING_MODULE,
                 billing_module_source=DEFAULT_BILLING_MODULE_SOURCE):
        self.timeout = timeout
        self.frida_port = frida_port
        self.billing_module = billing_module
        self.billing_module_source = billing_module_source
        self.events = {}
        self.payloads = {}
        self.session = None
        self.script = None
        self.device = None

    def __enter__(self):
        import frida
        import perangkat_claude as device

        self.device = device
        device.ADB = device.find_adb()
        device.pick_device()
        device.ensure_root()
        device.ensure_network()
        device.stop_frida_server()
        device.ensure_vending()
        pid = device.launch_app()
        if not pid:
            raise StateError("Proses aplikasi Claude gagal dimulai")
        try:
            device.ensure_frida_server(self.frida_port)
            ensure_billing_module(device, self.billing_module, self.billing_module_source)
            device.sh("forward", "tcp:%d" % self.frida_port, "tcp:%d" % self.frida_port)
            remote = frida.get_device_manager().add_remote_device("127.0.0.1:%d" % self.frida_port)
            self.session = remote.attach(pid)
            source = FRIDA_JS.replace(DEFAULT_BILLING_MODULE, self.billing_module)
            self.script = self.session.create_script(source)
            self.script.on("message", self._on_message)
            self.script.load()
            self._wait("ready")
            return self
        except Exception:
            device.stop_frida_server()
            raise

    def __exit__(self, exc_type, exc_value, traceback):
        if self.script:
            try:
                self.script.unload()
            except Exception:
                pass
        if self.session:
            try:
                self.session.detach()
            except Exception:
                pass
        if self.device:
            try:
                self.device.stop_frida_server()
            except Exception:
                pass

    def _on_message(self, message, _data):
        if message.get("type") != "send":
            payload = {"ev": "error", "where": "frida", "message": str(message)}
        else:
            payload = message.get("payload") or {}
        event = payload.get("ev", "")
        if not event:
            return
        self.payloads[event] = payload
        if event in self.events:
            self.events[event].set()
        if event == "error":
            for waiter in self.events.values():
                waiter.set()

    def _wait(self, event):
        if event not in self.payloads and "error" not in self.payloads:
            waiter = self.events.setdefault(event, threading.Event())
            if not waiter.wait(self.timeout):
                raise StateError("Timeout menunggu event Frida：%s" % event)
        if "error" in self.payloads:
            error = self.payloads.pop("error")
            raise StateError("%s：%s" % (error.get("where", "Frida"), error.get("message", error)))
        return self.payloads.get(event) or {}

    def query(self, products):
        print("   [host] query Claude SKU %s" % products, flush=True)
        self.events.setdefault("offers", threading.Event()).clear()
        self.payloads.pop("offers", None)
        self.payloads.pop("error", None)
        self.script.post({"type": "command", "action": "query", "products": products})
        rows = list(self._wait("offers").get("rows") or [])
        print("   [host] offers=%d" % len(rows), flush=True)
        return rows

    def launch(self, message):
        print("   [host] launch Claude checkout", flush=True)
        self.events.setdefault("launched", threading.Event()).clear()
        self.payloads.pop("launched", None)
        self.payloads.pop("error", None)
        self.script.post({"type": "command", **message})
        return self._wait("launched")
