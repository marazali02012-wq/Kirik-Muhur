import json,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 with p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'],ignore_default_args=['--disable-back-forward-cache']) as b:
  c=b.new_context();g=c.new_page();g.goto('data:text/html,visible1')
  d=c.new_cdp_session(g)
  g.evaluate("window.events=[];for(const k of ['visibilitychange','freeze','resume','pagehide','pageshow'])addEventListener(k,e=>events.push([k,document.visibilityState,e.isTrusted,e.persisted??null]),true)")
  d.send('Page.setWebLifecycleState',{'state':'frozen'})
  d.send('Page.setWebLifecycleState',{'state':'active'})
  print('CDP',g.evaluate('[document.visibilityState,events]'))
  g.goto('data:text/html,visible2');g.go_back()
  print('history',g.evaluate("[document.visibilityState,window.events||null,performance.getEntriesByType('navigation')[0].type]"))
