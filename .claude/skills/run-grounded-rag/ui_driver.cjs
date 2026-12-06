// Drive the Streamlit chat UI headlessly: ask questions, print answers, screenshot.
// Usage: node .claude/skills/run-grounded-rag/ui_driver.cjs [--url http://localhost:8501] [--out shot.png] "question 1" ["question 2" ...]
const { chromium } = require('playwright');
(async () => {
  const args = process.argv.slice(2);
  let url = 'http://localhost:8501', out = 'ui-screenshot.png';
  const qs = [];
  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--url') url = args[++i];
    else if (args[i] === '--out') out = args[++i];
    else qs.push(args[i]);
  }
  if (!qs.length) qs.push('What battery does the room sensor use?');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 1000 } });
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  const input = page.locator('[data-testid="stChatInputTextArea"]');
  await input.waitFor({ timeout: 30000 });
  // Sidebar health line: "Connected · N chunks indexed · demo mode" or "Backend not reachable".
  const side = page.locator('[data-testid="stSidebar"]');
  await side.getByText(/Connected|not reachable/).first().waitFor({ timeout: 15000 });
  // innerText starts with Material icon ligature names (e.g. "keyboard_double_arrow_left"); pick the status line.
  console.log('SIDEBAR:', (await side.innerText()).split('\n').find(l => /Connected|not reachable/.test(l)));
  for (const q of qs) {
    const before = await page.locator('[data-testid="stChatMessage"]').count();
    await input.fill(q);
    await input.press('Enter');
    // Wait for user + assistant messages, then for the spinner to go away.
    await page.waitForFunction(n => document.querySelectorAll('[data-testid="stChatMessage"]').length >= n + 2, before, { timeout: 60000 });
    await page.waitForFunction(() => !document.querySelector('[data-testid="stSpinner"]'), null, { timeout: 60000 });
    await page.waitForTimeout(500);
    const msgs = page.locator('[data-testid="stChatMessage"]');
    const last = (await msgs.nth((await msgs.count()) - 1).innerText()).trim();
    console.log(`Q: ${q}\nA: ${last}\n---`);
  }
  await page.screenshot({ path: out, fullPage: true });
  console.log('SCREENSHOT:', out);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
