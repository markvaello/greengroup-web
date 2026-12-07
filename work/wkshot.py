#!/usr/bin/python3.12
# Usage: wkshot.py URL OUT.png WIDTH HEIGHT [full] [js-to-run-before-shot]
import sys, gi
gi.require_version('Gtk', '3.0'); gi.require_version('WebKit2', '4.1')
from gi.repository import Gtk, WebKit2, GLib, Gdk


url, out, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
full = len(sys.argv) > 5 and sys.argv[5] == 'full'
js = sys.argv[6] if len(sys.argv) > 6 else ''

win = Gtk.OffscreenWindow(); win.set_default_size(W, H)
wv = WebKit2.WebView(); wv.set_size_request(W, H)
s = wv.get_settings()
s.set_user_agent('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' if W < 700 else
                 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15')
s.set_enable_write_console_messages_to_stdout(True)
s.set_enable_javascript(True)
win.add(wv); win.show_all()
logs = []

def done_shot(obj, res, _):
    try:
        surf = wv.get_snapshot_finish(res); surf.write_to_png(out); print('saved', out)
    except Exception as e: print('ERR', e)
    Gtk.main_quit()

def shoot():
    wv.get_snapshot(WebKit2.SnapshotRegion.FULL_DOCUMENT if full else WebKit2.SnapshotRegion.VISIBLE,
                    WebKit2.SnapshotOptions.NONE, None, done_shot, None)
    return False

def after_js(obj, res, _):
    try:
        v = wv.evaluate_javascript_finish(res)
        if v and not v.is_undefined(): print('JS:', v.to_string())
    except Exception as e: print('JSERR', e)
    GLib.timeout_add(int(__import__("os").environ.get("WAIT","1500")), shoot)

def run_js():
    if js: wv.evaluate_javascript(js, -1, None, None, None, after_js, None)
    else: GLib.timeout_add(100, shoot)
    return False

def on_load(w, ev):
    if ev == WebKit2.LoadEvent.FINISHED: GLib.timeout_add(3500, run_js)

wv.connect('load-changed', on_load)
wv.load_uri(url)
GLib.timeout_add(60000, Gtk.main_quit)
Gtk.main()
