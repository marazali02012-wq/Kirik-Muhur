from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
 with p.chromium.launch(executable_path=os.environ['CHROME'], args=['--no-sandbox'],ignore_default_args=['--disable-backgrounding-occluded-windows','--disable-background-timer-throttling','--disable-renderer-backgrounding']) as b:
  c=b.new_context()
  g=c.new_page();g.goto('data:text/html,TAB1')
  g.evaluate("window.theEvents=[];document.addEventListener('visibilitychange',e=>theEvents.push([document.visibilityState,e.isTrusted]));")
  h=c.new_page();h.goto('data:text/html,TAB2');h.bring_to_front();h.wait_for_timeout(300)
  print('tabs',g.evaluate("[document.visibilityState,theEvents]"))
  d=c.new_cdp_session(g)
  try:
   info=d.send('Browser.getWindowForTarget');print('window',info);d.send('Browser.setWindowBounds',{'windowId':info['windowId'],'bounds':{'windowState':'minimized'}})
   h.wait_for_timeout(300);print('minimized',g.evaluate("[document.visibilityState,theEvents]"))
  except Exception as e: print('minimized unsupported',str(e))
  g.bring_to_front();print('restored',g.evaluate("[document.visibilityState,theEvents]"))
