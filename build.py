"""Builds the static Taskwright site. Run: python3 build.py  (writes the .html pages next to this file)."""
from pathlib import Path
from html import escape
import re

OUT = Path(__file__).parent
NAME = "Taskwright"

# ---------- shared visuals ----------
VIS = {
 "agents": '''<div class="tasks" role="img" aria-label="An agent working through a task list, one step waiting for approval">
  <div class="done"><span class="box">✓</span><span>Read new inquiry</span></div>
  <div class="done"><span class="box">✓</span><span>Check calendar</span></div>
  <div class="done"><span class="box">✓</span><span>Update CRM</span></div>
  <div class="wait"><span class="box"></span><span>Send quote · needs your OK</span></div></div>''',
 "mcp": '''<div class="stack" role="img" aria-label="An AI assistant connects through an MCP server to CRM, stock and accounting">
  <div class="hot"><span>AI assistant</span><span>↓</span></div>
  <div class="mid"><span>MCP server</span><span>auth · logs</span></div>
  <div><span>CRM</span><span>Stock</span><span>Books</span></div></div>''',
 "calls": '''<div class="call"><div class="wave" aria-hidden="true"></div><small>Booked Thu 10:30 · CRM updated</small></div>''',
 "chat": '''<div class="chat" role="img" aria-label="Example chat"><div class="bubble">Is my order ready for pickup?</div><div class="bubble r">Yes. Order 4471 is ready at the front counter until 8 pm.</div></div>''',
 "pos": '''<div class="receipt" role="img" aria-label="A sample receipt"><div><span>2× Cold brew</span><span>9.00</span></div><div><span>1× Bagel</span><span>3.50</span></div><hr><div class="t"><span>Total</span><span>12.50</span></div><div><span>Stock synced</span><span>✓</span></div></div>''',
 "web": '''<div class="browser" aria-hidden="true"><div class="bar"><i></i><i></i><i></i></div><div class="body"><b></b><s></s><s style="width:80%"></s><u></u></div></div>''',
}
def vflow(steps, hot=1, you=None, label=""):
    parts = []
    for i, s in enumerate(steps):
        cls = "node hot" if i == hot else ("node you" if i == you else "node")
        parts.append(f'<span class="{cls}">{escape(s)}</span>')
    return f'<div class="flow" role="img" aria-label="{escape(label or " then ".join(steps))}">' + '<i>↓</i>'.join(parts) + '</div>'

# ---------- content ----------
SERVICES = [
 dict(slug="agentic-ai", key="agents", name="Agentic AI", short="Agents",
  line="Agents that take a task from request to done, inside the tools you already use.",
  intro="An AI agent works through a task step by step inside your tools, and checks with you before anything important.",
  tasks=[("Qualify new inquiries","Reads each lead and scores it against your criteria."),
         ("Update your CRM","Creates and updates contacts, deals and notes."),
         ("Draft follow-ups and quotes","Writes the email or quote and waits for your OK."),
         ("Route requests","Sends each request to the right person or team."),
         ("Prepare reports","Pulls numbers together on a schedule."),
         ("Chase loose ends","Reminds people and follows up on open items.")],
  flow=["Request comes in","Agent plans the steps","Works in your tools","You approve","Done and logged"], you=3,
  tech=[("Agent design","Multi-step agents that plan, use tools and check results before moving on."),
        ("Multi-agent workflows","Specialised agents hand work to each other, with human approval gates between steps."),
        ("Connections","APIs, webhooks and MCP servers into your existing systems."),
        ("Permissions","Each agent gets only the tools and actions it needs, scoped per role."),
        ("Audit trail","Every run, tool call and approval is logged and reviewable."),
        ("Testing","Agents are tested against real example cases before launch and monitored after.")]),
 dict(slug="mcp", key="mcp", name="MCP services", short="MCP",
  line="A standard way for AI to securely use your business tools.",
  intro="MCP (Model Context Protocol) lets AI assistants work with your systems. We build the connection, decide what the AI can do, and log every action.",
  tasks=[("Look up customers","Ask your assistant about a customer and get the record from your CRM."),
         ("Check stock and orders","Live answers from your inventory and order systems."),
         ("Create tickets and tasks","Turn a conversation into a ticket or task in the right tool."),
         ("Pull reports","Query your database in plain English, with read-only access if you prefer."),
         ("Connect internal tools","Give AI access to the systems only your business uses."),
         ("Control access","Choose which people and which AI tools can use each connection.")],
  flow=["AI assistant asks","MCP server checks permission","Your tool responds","Action logged"], you=None,
  tech=[("What we build","Custom MCP servers for REST and GraphQL APIs, databases and internal tools."),
        ("Authentication","OAuth 2.0 or API keys, with secrets kept out of prompts and code."),
        ("Permissions","Tools exposed per role; read-only and write actions separated."),
        ("Activity logs","Every request recorded with who, what and when."),
        ("Compatibility","Works with AI assistants and agent frameworks that support MCP."),
        ("Hosting","Run in your cloud account or managed by us.")]),
 dict(slug="call-agents", key="calls", name="Call agents", short="Call agents",
  line="AI that answers the phone, books the appointment and updates the CRM.",
  intro="Voice agents handle inbound and outbound calls, then write a summary to your CRM and hand off to a person when needed.",
  tasks=[("Answer every call","Pick up after hours and when your team is busy."),
         ("Qualify leads","Ask your questions and capture the answers."),
         ("Book and reschedule","Check your calendar live and confirm a time."),
         ("Send reminders","Reduce no-shows with calls or texts before appointments."),
         ("Summarize to CRM","Each call becomes a short note on the right record."),
         ("Hand off to a person","Transfer the call when a human should take over.")],
  flow=["Call comes in","Agent answers","Books or qualifies","CRM updated","Person if needed"], you=4,
  note="Rules on call recording, AI disclosure, consent and outbound calling vary by state and country. We review them for your location before any call agent goes live.",
  tech=[("Telephony","Inbound and outbound calling on your existing or a new number."),
        ("Voice","Speech-to-text and text-to-speech tuned for natural conversation."),
        ("Live lookups","Calendar and CRM checks during the call."),
        ("Records","Transcripts and summaries saved to your CRM."),
        ("Handoff","Warm transfer to staff, with the context passed along."),
        ("Disclosure","Configurable AI disclosure and consent scripts per location.")]),
 dict(slug="chatbots", key="chat", name="Dynamic chatbots", short="Chatbots",
  line="Answers from your live data, on your website and WhatsApp.",
  intro="Chatbots that look up real information, like orders, bookings and stock, rather than repeating a fixed script.",
  tasks=[("Order status","Customers check where their order is, any time."),
         ("Bookings","Take, change and cancel bookings in chat."),
         ("Questions from your documents","Answers drawn from your policies, menus and guides."),
         ("Lead capture","Collect contact details and pass them to your CRM."),
         ("Multilingual replies","Answer customers in their language."),
         ("Handoff to staff","Pass the conversation to a person when needed.")],
  flow=["Customer asks","Bot checks live data","Answers or books","Staff if needed"], you=3,
  tech=[("Knowledge","Retrieval over your documents, kept up to date as they change."),
        ("Live data","API lookups for orders, bookings and stock."),
        ("Channels","Website widget, WhatsApp and in-app chat."),
        ("Languages","Multilingual understanding and replies."),
        ("Handoff","Human takeover with full conversation history."),
        ("Guardrails","Topic limits and fallback answers for questions it shouldn't handle.")]),
 dict(slug="pos", key="pos", name="POS setup", short="POS",
  line="A point of sale that fits your business, set up and connected.",
  intro="We help you choose a POS, install the hardware, move your products over and connect it to the rest of your business.",
  tasks=[("Choose the right system","A needs assessment before you buy anything."),
         ("Set up the hardware","Terminals, printers, scanners and payment devices."),
         ("Move your catalog","Products, prices and inventory migrated from your old system."),
         ("Connect your tools","Accounting, CRM and online ordering linked to sales."),
         ("Train your staff","Hands-on training so day one goes smoothly."),
         ("Ongoing support","Help when something changes or breaks.")],
  flow=["Assess needs","Select system","Install and migrate","Connect tools","Train and support"], you=None,
  tech=[("Migration","Catalog and inventory import from spreadsheets or your previous system's export or API."),
        ("Integrations","Accounting, CRM, e-commerce and online ordering."),
        ("Hardware","Configuration of terminals, printers, scanners and network."),
        ("Payments","Payment device setup with your chosen processor."),
        ("Data","Sales and stock data available for dashboards and agents.")]),
 dict(slug="web-apps", key="web", name="Web & apps", short="Web & apps",
  line="Websites, online stores and apps that connect to the rest of your business.",
  intro="From a business website to a full mobile app, built to work with your other systems.",
  tasks=[("Business websites","Fast, mobile-friendly sites that are easy to update."),
         ("Online stores","E-commerce connected to your stock and POS."),
         ("Web apps and portals","Customer portals, booking systems and internal tools."),
         ("iOS and Android apps","Mobile apps for your customers or your team."),
         ("Dashboards","Sales, calls and inventory in one view."),
         ("Care and hosting","Updates, monitoring and hosting after launch.")],
  flow=["Plan","Design","Build in short cycles","Launch","Maintain"], you=None,
  tech=[("Web","Modern web frameworks, responsive and accessible by default."),
        ("Mobile","Native or cross-platform iOS and Android."),
        ("Back end","APIs, databases and admin panels."),
        ("Integrations","Payments, CRM, POS and AI features via APIs."),
        ("Delivery","Automated testing, deployment and monitoring.")]),
]

# extra depth for service pages and the services hub (no numbers, clients or results)
SVC_MORE = {
 "agentic-ai": dict(
  obj='<div class="obj"><span class="meta">Task · new inquiry</span><b>Lead scored, CRM updated</b><span class="pill">Approve follow-up</span></div>',
  gets=["Agents running on the tasks we agreed, inside your tools","A short guide for your team on what each agent does","An activity log of every run, step and approval","A list of rules the agent follows, written in plain English"],
  needs=["One person who knows the task and can answer questions","Access to the tools involved (we set up limited accounts)","A handful of real examples of the task done well","Who should approve what before it goes out"],
  qs=[("Will the agent do things without asking?","Only the steps you agree are safe to run alone. Anything that goes to a customer or moves money waits for approval."),
      ("What if it gets something wrong?","It works from your examples and rules, every step is logged, and we review mistakes and adjust it."),
      ("Do we have to change our tools?","No. Agents work inside the tools you already use.")]),
 "mcp": dict(
  obj='<div class="obj"><span class="meta">CRM · lookup</span><b>Allowed ✓ read-only</b><span class="meta">Logged: who, what, when</span></div>',
  gets=["MCP servers for the tools we agreed on","A permission list: who and which AI tools can use each one","Activity logs you can review","Setup notes for your IT person or developer"],
  needs=["A list of the tools you want AI to reach","Admin access, or someone who has it, for each tool","A decision on read-only versus write actions","Where it should run: your cloud or ours"],
  qs=[("Do I need to understand MCP?","No. It is the plumbing. You decide what the AI may see and do, and we build the rest."),
      ("Can AI see everything in our systems?","Only what you allow. Each connection is limited per role, and read and write actions are separate."),
      ("Which AI assistants work with it?","Assistants and agent tools that support MCP. We check yours during discovery.")]),
 "call-agents": dict(
  obj='<div class="obj"><span class="meta">Incoming call · 8:14 pm</span><b>Booked Thu 10:30</b><span class="meta">Summary saved to CRM</span></div>',
  gets=["A call agent on your existing or a new number","A call script and questions you have signed off","Call summaries on the right CRM record","A clear handoff path to your staff"],
  needs=["Your opening hours, services and booking rules","Calendar and CRM access","The questions you ask every caller","Who takes over when a person is needed"],
  qs=[("Will callers know it's AI?","Disclosure rules differ by location. We set the agent to disclose where required, and you can choose to disclose everywhere."),
      ("Can it transfer to a person?","Yes. It passes the call with a short summary so the caller doesn't repeat themselves."),
      ("Can we keep our number?","Usually yes. We check with your phone provider during setup.")]),
 "chatbots": dict(
  obj='<div class="obj chat"><div class="bubble">Where is order #3021?</div><div class="bubble r">Out for delivery, arriving today.</div></div>',
  gets=["A chatbot on your website, WhatsApp or app","Connections to the live data it answers from","A list of topics it will and won't handle","A way for staff to take over a conversation"],
  needs=["Your policies, menus, guides or FAQs","Access to the systems with live data (orders, bookings, stock)","The questions customers ask most","Who picks up handed-off chats"],
  qs=[("Will it make things up?","It answers from your documents and live data, and says it doesn't know when it can't find an answer."),
      ("Can it work on WhatsApp?","Yes, as well as your website and in-app chat."),
      ("How do we keep it up to date?","When your documents change, it uses the new version. We also review questions it couldn't answer.")]),
 "pos": dict(
  obj='<div class="obj"><div class="kv"><span>Catalog</span><b class="good">Moved ✓</b></div><div class="kv"><span>Payments</span><b class="good">Live ✓</b></div><div class="kv"><span>Staff</span><b>Trained</b></div></div>',
  gets=["A recommendation on which POS fits, with reasons","Hardware installed and tested","Your products, prices and stock moved over","Your team trained, plus a short how-to sheet"],
  needs=["How you sell today: counter, online, phone","Your current product list or old system export","Which accounting or online tools it should connect to","A quiet time for install and training"],
  qs=[("Do you sell POS hardware?","We help you pick and set it up. You buy from the provider, so there is no lock-in to us."),
      ("Can you move our products from the old system?","Usually, from a spreadsheet or the old system's export."),
      ("What happens if something breaks?","We offer ongoing support, and we show your team the common fixes.")]),
 "web-apps": dict(
  obj='<div class="obj"><span class="meta">yourbusiness.com</span><b>Book online · live</b><span class="meta">Synced to POS and CRM</span></div>',
  gets=["A working website, store or app","Connections to your POS, CRM or payments as agreed","An easy way to update content yourself","Hosting and care, if you want it"],
  needs=["What the site or app must do, in your words","Your logo, photos and text (or we help write it)","Access to the tools it connects to","One person to review demos"],
  qs=[("Can you work with our existing site?","Yes. We can improve it, or rebuild when that is simpler."),
      ("Who owns it?","You do: the code, the content and the accounts."),
      ("Do you build mobile apps too?","Yes, for iOS and Android, for your customers or your team.")]),
}
SOL_MORE = {
 "never-miss-a-lead":("We would start with the call agent on after-hours calls only.","Your calendar, your CRM and the questions you ask new leads."),
 "smart-retail":("We would start by getting the POS and stock to agree at one location.","Your product list, how you count stock today and which POS you use, if any."),
 "connected-business":("We would start with read-only answers from two or three tools.","A list of the tools your team checks most, and who can see what."),
 "front-desk":("We would start with reminders, then add booking by phone and chat.","Your calendar, booking rules and the reminder wording you like."),
 "paperwork":("We would start with one document type, such as supplier invoices.","A few example documents and access to the tool they go into."),
 "online-ordering":("We would start with pickup orders landing in the POS.","Your menu or product list, prices and your POS details."),
 "support-desk":("We would start with your ten most common questions on the website.","Your policies, FAQs and a sample of real customer questions."),
}
IND_MORE = {
 "retail":(["smart-retail","online-ordering","support-desk"],[("Do we need a new POS?","Not always. We first check whether your current one can connect.")]),
 "restaurants":(["online-ordering","front-desk","support-desk"],[("Can it take bookings during the rush?","Yes. It answers every call, so staff don't have to leave the floor.")]),
 "clinics":(["front-desk","never-miss-a-lead","support-desk"],[("Does it give medical advice?","No. Anything clinical goes straight to your staff.")]),
 "real-estate":(["never-miss-a-lead","front-desk","paperwork"],[("Can it book viewings for several agents?","Yes. It checks each agent's calendar before booking.")]),
 "services":(["paperwork","never-miss-a-lead","front-desk"],[("Will it send quotes on its own?","No. It drafts them and you approve before anything goes out.")]),
 "startups":(["connected-business","support-desk","online-ordering"],[("Can you join our existing codebase?","Yes. We work in your repo, with your tools and review process.")]),
}
WONT = [("Make up results.","No invented numbers, clients or reviews, on this site or in a proposal."),
 ("Let AI act alone on anything important.","Customer messages, money and records wait for a person's approval unless you choose otherwise."),
 ("Lock you in.","You own the accounts, code and data. We document how it works."),
 ("Sell you more than you need.","If a simpler tool or no AI is the better answer, we say so.")]
# Tools section: Sairam picks from TOOL_OPTIONS; only names in TOOLS_PICKED are shown as confirmed.
# Until a group has picks, its options show as dashed placeholders. Names only, no logos or partner claims.
TOOL_OPTIONS = [
 ("AI models", ["OpenAI (GPT)","Anthropic (Claude)","Google (Gemini)","Open-source models (Llama, Mistral)"]),
 ("Agents and automation", ["LangChain / LangGraph","OpenAI Agents SDK","Claude Agent SDK","CrewAI","n8n","Zapier","Make"]),
 ("MCP", ["MCP TypeScript SDK","MCP Python SDK"]),
 ("Voice and calls", ["Twilio","Vapi","Retell AI","ElevenLabs","Deepgram"]),
 ("Chat channels", ["WhatsApp Business Platform","Website chat widget","Intercom"]),
 ("CRMs", ["HubSpot","Salesforce","Zoho CRM","Pipedrive","GoHighLevel"]),
 ("POS and payments", ["Square","Clover","Toast","Shopify POS","Lightspeed","Stripe"]),
 ("Web and apps", ["Next.js","React","React Native","Flutter","Node.js","Python"]),
 ("Data and cloud", ["PostgreSQL","Supabase","Firebase","AWS","Google Cloud","Microsoft Azure","Vercel"]),
]
TOOLS_PICKED = set()
def tools_section():
    rows = ""
    for grp, opts in TOOL_OPTIONS:
        picked = [o for o in opts if o in TOOLS_PICKED]
        chips = "".join(f'<span class="tool">{escape(o)}</span>' for o in picked) if picked else "".join(f'<span class="tool ph">{escape(o)}</span>' for o in opts)
        rows += f'<div class="tgroup"><b>{grp}</b><div class="tools-row">{chips}</div></div>'
    note = "" if TOOLS_PICKED else '<p class="aside"><span class="ph">[Options shown. To be confirmed: only the tools picked will stay.]</span></p>'
    return f'''<section class="sec" id="tools"><div class="sec-top"><h2 class="h-lg cond">Tools we <i>work with</i></h2>{note}</div>
<div class="tgroups">{rows}</div><p class="nextline">We pick tools to fit your business and the systems you already use. Names are listed for reference only and don't imply a partnership.</p></section>'''

SOLUTIONS = [
 dict(slug="never-miss-a-lead", name="Every lead answered", inc="Call agent · Chatbot · CRM automation",
  problem="Missed calls and slow follow-up.", flow=["Call or chat comes in","Agent qualifies","CRM updated","Follow-up sent"], you=3, hot=1),
 dict(slug="smart-retail", name="Stock that adds up", inc="POS · Inventory dashboard · Customer chatbot",
  problem="Sales and stock data that don't match.", flow=["POS sale","Stock updated","Dashboard","Chatbot knows stock"], you=None, hot=0),
 dict(slug="connected-business", name="One place to ask", inc="MCP servers · Internal agents · Knowledge assistant",
  problem="Staff switching between too many tools.", flow=["Staff asks a question","Agent searches tools","Answer with sources"], you=None, hot=1),
 dict(slug="front-desk", name="Bookings and reminders", inc="Call agent · Chatbot · Reminders",
  problem="Staff tied up booking, rescheduling and reminding.", flow=["Customer calls or chats","Agent books the slot","Reminder sent","Staff for anything else"], you=3, hot=1),
 dict(slug="paperwork", name="Invoices and email, handled", inc="Workflow automation · Agents · Approvals",
  problem="Invoices, emails and reports eating the week.", flow=["Invoice or email arrives","Agent reads and files it","Drafts the entry","You approve"], you=3, hot=1),
 dict(slug="online-ordering", name="Online ordering", inc="Web & apps · POS · Chatbot",
  problem="Phone orders, typos and a menu that's out of date.", flow=["Customer orders online","Order lands in the POS","Stock and menu update","Chatbot answers order status"], you=None, hot=0),
 dict(slug="support-desk", name="Customer questions, answered", inc="Chatbot · Knowledge assistant · Managed support",
  problem="The same customer questions, all day, every day.", flow=["Customer asks","Bot answers from your docs","Hard questions to staff","Answers improve monthly"], you=2, hot=1),
]
INDUSTRIES = [
 ("retail","Retail","Stores","POS and stock that agree, and a chatbot that knows what's on the shelf.",
  ["Set up a POS that syncs sales and stock","Answer “do you have this in stock?” in chat","Show daily sales and low stock on one dashboard"],["pos","chatbots","web-apps"]),
 ("restaurants","Food","Restaurants","Reservations and order questions by phone and chat.",
  ["Take reservations by phone, day or night","Answer menu and hours questions on WhatsApp","Send online orders straight to the POS"],["call-agents","chatbots","pos"]),
 ("clinics","Health","Clinics","Booking, reminders and follow-ups, with a person for anything clinical.",
  ["Book and reschedule appointments by phone","Send reminders before visits","Pass anything clinical to your staff"],["call-agents","chatbots","agentic-ai"]),
 ("real-estate","Property","Real estate","Every inquiry qualified, logged and followed up.",
  ["Qualify buyer and renter inquiries","Book viewings into agents' calendars","Log every lead and follow-up in the CRM"],["agentic-ai","call-agents","chatbots"]),
 ("services","Services","Service businesses","Quotes, scheduling and invoicing with fewer manual steps.",
  ["Draft quotes from a short form or call","Schedule jobs and send confirmations","Prepare invoices for your review"],["agentic-ai","mcp","call-agents"]),
 ("startups","Startups","Startups","Web and mobile apps, internal tools and AI features.",
  ["Build your web app or mobile app","Add AI features that use your own data","Connect your product to other tools with MCP"],["web-apps","mcp","agentic-ai"])]
STEP_GETS = ["a short list of problems worth solving","a workflow map and a written scope","working demos every cycle","go-live, testing and team training","monitoring, fixes and improvements"]
STEPS = [("Discover","We learn how your business runs and where time is lost."),
 ("Design","We map the workflow and agree on scope before building."),
 ("Build","We develop in short cycles and show you working demos."),
 ("Launch","We test, deploy and train your team."),
 ("Support","We monitor, fix and improve as your needs change.")]
STEP_DETAIL = [
 (["Short calls with you and the people who do the work","A look at the tools you use today and where time goes","A ranked list of tasks worth handing off"],
  ["Walk us through a normal week","Share access or screenshots of the tools involved"]),
 (["A map of the workflow, step by step, with who approves what","A written scope: what we build first, what comes later","Rules for what the AI may and may not do"],
  ["Review the map and the scope","Decide the approval points"]),
 (["Work in short cycles, each ending in a demo","Connect your tools with limited, logged access","Test against real examples of your work"],
  ["Watch the demos and tell us what's off","Send real examples to test with"]),
 (["Final testing with your team","Go-live, often starting with one task or one location","Training and a short how-to guide"],
  ["Pick the go-live date","Have the team try it with us"]),
 (["Watch how it runs and fix what breaks","Review questions it couldn't handle and improve it","Add the next task when you're ready"],
  ["Tell us when something changes in your business","Decide what to hand off next"]),
]
def process_html():
    # each step is one line until opened; the who-does-what detail sits inside
    rows = "".join(f'''<details class="pstep"><summary><span class="pnum">0{i+1}</span><span class="phead2"><h3>{t}</h3><p>{escape(d)}</p></span><span class="pgot"><span class="meta">You get</span>{escape(g[0].upper()+g[1:])}</span><span class="splus" aria-hidden="true"></span></summary>
<div class="pcols"><div><span class="meta">What we do</span><ul class="plain">{"".join(f"<li>{escape(x)}</li>" for x in we)}</ul></div>
<div><span class="meta">What you do</span><ul class="plain">{"".join(f"<li>{escape(x)}</li>" for x in you)}</ul></div></div></details>''' for i,((t,d),g,(we,you)) in enumerate(zip(STEPS,STEP_GETS,STEP_DETAIL)))
    return f'<div class="process">{rows}</div>'
FAQ = [("Getting started",[
  ("Do I need to be technical to work with you?","No. We explain everything in plain English, handle the setup, and train your team."),
  ("Where do we start?","With a consultation. We look at how your business runs and suggest the first task worth automating."),
  ("How much does it cost and how long does it take?","It depends on scope. After discovery we give you a written scope with a price and timeline before any work starts.")]),
 ("AI and safety",[
  ("What's the difference between a chatbot and an AI agent?","A chatbot answers questions. An agent completes tasks, such as updating your CRM or booking an appointment, and can ask for approval first."),
  ("Will the AI do things without asking me?","Only what you allow. We set permissions for each task and add approval steps wherever you want a person to decide."),
  ("Can it work with the tools we already use?","Usually, yes, through their APIs or a custom MCP server. We confirm what's possible during discovery."),
  ("Are AI phone calls legal where I operate?","Rules on call recording, AI disclosure, consent and outbound calling vary by state and country. We review them for your location before launch.")]),
]
TECH = [("Architecture","Agents run as services that call your tools through APIs or MCP servers. Each tool call is permission-checked and logged."),
 ("MCP","We build MCP servers that expose your systems as tools with typed inputs, scoped permissions and activity logs."),
 ("Security","Least-privilege access, secrets stored outside code and prompts, and approval gates for sensitive actions."),
 ("Data","We design around your data requirements. Industry compliance needs are scoped per project and discussed up front."),
 ("Integrations","REST and GraphQL APIs, webhooks, databases, and file-based imports where no API exists."),
 ("Quality","Agents are tested against real example cases before launch, then monitored for errors, cost and drift."),
 ("Hosting","Deployed in your cloud account or managed by us."),
 ("Tools","See the tools we work with, below.")]

# ---------- page shell ----------
# big line drawings behind the solution and industry mockups (Tabler Icons, MIT, vendored in assets/art)
ART_FOR = {"retail":"building-store","restaurants":"tools-kitchen-2","clinics":"stethoscope","real-estate":"home","services":"tool","startups":"rocket",
  "never-miss-a-lead":"phone-call","smart-retail":"package","connected-business":"topology-star-3","front-desk":"calendar-event","paperwork":"file-invoice","online-ordering":"shopping-bag","support-desk":"headset"}
def icon(name, cls="fart"):
    svg = (Path(__file__).parent / "assets/art" / (name + ".svg")).read_text()
    inner = re.search(r">(.*)</svg>", svg, re.S).group(1)
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner.strip()}</svg>'
def art(slug):
    svg = (Path(__file__).parent / "assets/art" / (ART_FOR[slug] + ".svg")).read_text()
    inner = re.search(r">(.*)</svg>", svg, re.S).group(1)
    return f'<svg class="fart" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width=".55" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner.strip()}</svg>'

# soft two-tone shades: sand, mist blue, sage, orange (brand), blush, stone, lilac grey
TINTS = ["linear-gradient(150deg,#f3ece1,#e4d6c2)","linear-gradient(150deg,#eaeff4,#d3dde7)","linear-gradient(150deg,#ebf0e6,#d3dfcc)",
 "linear-gradient(150deg,#ff8a50,#ff5f1f)","linear-gradient(150deg,#f8ebe5,#efd3c6)","linear-gradient(150deg,#f1f0ec,#dfddd5)","linear-gradient(150deg,#eeebf3,#dad5e5)"]
# businesses that fit the same patterns; shown as a moving strip under Who we help (types, not clients)
MARQ = ["Dental offices","Salons and spas","Gyms and studios","Law firms","Accounting firms","Agencies","Contractors","Online shops","Hotels","Auto repair","Property managers","Distributors"]
BOOK = "https://calendar.app.google/SvhadUQPa7rXF4X48"
EMAIL = "saiatluri11@gmail.com"
PHONE, PHONE_TEL = "+1 832-821-8934", "+18328218934"
BOOK_ATTR = f'href="{BOOK}" target="_blank" rel="noopener"'
NAV = [("Services","services.html"),("Solutions","solutions.html"),("Industries","industries.html"),("About","about.html")]
def head(title, desc):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(title)}</title><meta name="description" content="{escape(desc)}">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,400..900;1,62..125,200..500&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="assets/site.css"></head><body>'''
def header(cur):
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>' for t,h in NAV)
    menu = "".join(f'<a href="{h}">{t}</a>' for t,h in NAV+[("How we work","about.html#process"),("FAQ","faq.html"),("Technical overview","technical.html"),("Contact","contact.html")])
    return f'''<header class="top"><div class="wrap">
<a class="logo" href="index.html"><i aria-hidden="true"></i>{NAME.upper()}</a>
<div class="links">{links}<a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a>
<details class="menu"><summary>Menu</summary><nav aria-label="Menu">{menu}</nav></details></div></div></header><main>'''
def band(title='Hand off the <em>first task.</em>', text="Tell us what eats your week. We'll suggest where to start."):
    return f'''<div class="wrap"><section class="band"><canvas class="art band-art" data-seed="21" data-dark aria-hidden="true"></canvas><h2 class="h-xl cond">{title}</h2>
<div class="row"><p>{text}</p><a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a></div></section></div>'''
def footer():
    svc = "".join(f'<a href="{s["slug"]}.html">{s["name"]}</a>' for s in SERVICES)
    return f'''</main><footer><div class="wrap">
<div class="brand"><a class="logo" href="index.html"><i aria-hidden="true"></i>{NAME.upper()}</a><p class="meta" style="margin-top:10px"><a href="tel:{PHONE_TEL}">{PHONE}</a> · <a href="mailto:{EMAIL}?subject=Hello%20Taskwright">Email us</a><br>Based in the United States. © 2026. Taskwright is a working name.</p></div>
<nav aria-label="Services"><span class="meta">Services</span><a href="services.html">All services</a>{svc}</nav>
<nav aria-label="Company"><span class="meta">Company</span><a href="solutions.html">Sample solutions</a><a href="industries.html">Industries</a><a href="about.html#process">How we work</a><a href="about.html">About</a></nav>
<nav aria-label="Help"><span class="meta">Help</span><a href="faq.html">FAQ</a><a href="technical.html">Technical overview</a><a href="contact.html">Contact</a></nav>
</div></footer><script src="assets/lenis.min.js"></script><script src="assets/site.js"></script></body></html>'''
def page(fn, title, desc, cur, body):
    (OUT/fn).write_text(head(title, desc)+header(cur)+body+footer(), encoding="utf-8")

def chips(cur=None):
    return '<nav class="chips" aria-label="Services">' + "".join(
        f'<a class="chip" href="{s["slug"]}.html"{" aria-current=\"page\"" if s["slug"]==cur else ""}>{s["short"]}</a>' for s in SERVICES) + '</nav>'
WORDS = {"agents":"Agents","mcp":"MCP","calls":"Calls","chat":"Chatbots","pos":"POS","web":"Apps"}
SOL_WORDS = ["Leads","Stock","Ask"]
def card(s, tag="a"):
    return f'<a class="card" href="{s["slug"]}.html" data-word="{WORDS[s["key"]]}" data-sub="{s["name"]}"><div class="vis">{VIS[s["key"]]}</div><div class="cap"><b>{s["name"]}</b><span class="go" aria-hidden="true">→</span></div></a>'
def sol_vis(o):
    return vflow(o["flow"], hot=o["hot"], you=o["you"])

IND_OBJ = {
 "retail": '<div class="obj"><div class="kv"><span>POS</span><b>12</b></div><div class="kv"><span>Website</span><b class="good">12 ✓</b></div></div>',
 "restaurants": '<div class="obj chat"><div class="bubble">Table for 4 at 8?</div><div class="bubble r">Booked ✓ See you at 8</div></div>',
 "clinics": '<div class="obj"><div class="kv"><span>Reminder</span><b class="good">Sent ✓</b></div><div class="kv"><span>Tue 9:00</span><b>Confirmed</b></div></div>',
 "real-estate": '<div class="obj"><span class="meta">New lead</span><b>Viewing booked</b><span class="meta">Sat 11:00 · logged in CRM</span></div>',
 "services": '<div class="obj"><span class="meta">Quote #104</span><b>$ ready to send</b><span class="pill">Approve</span></div>',
 "startups": '<div class="obj"><span class="meta">app.yourco.com</span><b>AI search · live</b></div>',
}
MINIS = ["CRM","Calendar","Invoices","Stock","WhatsApp","Email","Leads","Reports","Bookings"]
# ---------- pages ----------
ring = "".join(card(s) for s in SERVICES) + "".join(
    f'<a class="card" href="solutions.html#{o["slug"]}" data-word="{SOL_WORDS[k]}" data-sub="Sample: {o["name"]}"><div class="vis"><span class="sample">Sample solution</span>{sol_vis(o)}</div><div class="cap"><b>{o["name"]}</b><span class="go" aria-hidden="true">→</span></div></a>' for k,o in enumerate(SOLUTIONS[:3]))
BA = [("Missed calls","Booked appointments","call-agents","Call agents","scene-calls"),
      ("Copy-paste between tools","Systems that talk to each other","mcp","MCP + agents","scene-connect"),
      ("Stock that never matches","One set of numbers","pos","POS setup","scene-stock")]
page("index.html", f"{NAME} — AI that does the work", "AI agents, MCP, call agents, chatbots, POS and web for small and mid-sized US businesses.", "index.html", f'''
<section class="c3d" data-tone="dark" id="services" aria-label="What we build">
<div class="carousel" aria-roledescription="carousel" aria-label="Services and sample solutions">
<div class="stage" id="stage" tabindex="0" aria-label="Carousel. Use left and right arrow keys."><div class="ring" id="ring">{ring}{"".join(f'<span class="mini" style="--j:{j}" aria-hidden="true"><b>{m}</b></span>' for j,m in enumerate(MINIS))}</div></div>
<div class="cword"><p class="word" id="cword" aria-live="polite"><span>Agents</span></p><a class="view" id="cview" href="agentic-ai.html"><span id="csub">Agentic AI</span> <span aria-hidden="true">→</span></a></div>
<div class="ctrl wrap"><span class="count" id="count" aria-live="polite"><b>01</b> / 09</span>
<div class="btns"><button id="prev" aria-label="Previous">←</button><button id="next" aria-label="Next">→</button></div>
<span class="meta hint">Drag to turn it</span><div class="track" aria-hidden="true"><i id="bar"></i></div></div>
</div>
<div class="hx-foot wrap"><p class="hx-scroll">Scroll<br>to explore</p><p class="hx-tag">AI that does the work,<br>for small and mid-sized businesses</p>
<a class="hx-btn" href="services.html"><i aria-hidden="true">→</i><span>See services</span></a></div></section>
<section class="hx-top wrap" aria-label="{NAME}"><p class="hx-name"><span id="hxname">{NAME}</span></p></section>
<section class="pin" data-tone="dark" id="pin"><div class="pin-in"><div class="wrap">
<h1 class="big" aria-label="AI that does the work"><span class="ln"><span>AI that</span></span><span class="ln it"><span>does</span></span><span class="ln"><span>the <em>work.</em></span></span></h1>
<div class="hero-foot"><p>AI agents and the software around them, connected to the tools you already use.</p></div>
<div class="feed" id="feed" aria-label="Example agent activity" aria-live="off">
 <div class="toast"><i class="dot ok"></i><span>Booked Thu 10:30 for a new lead</span></div>
 <div class="toast"><i class="dot ok"></i><span>CRM updated with call summary</span></div>
 <div class="toast"><i class="dot wait"></i><span>Quote ready · waiting for your OK</span></div>
</div>
</div></div></section>



<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond" data-speed=".06">Answers vs. <i>work</i></h2><p class="aside">Most chatbots stop at a reply. Ours finish the job, and ask you before anything important goes out.</p></div>
<div class="versus" id="versus">
 <div class="vs"><span class="meta">A typical chatbot</span><h3 class="cond">Answers the question</h3>
  <ol aria-label="Chatbot steps"><li><b>1</b>Customer asks to book</li><li><b>2</b>Bot replies with a phone number</li><li class="dead"><b>3</b>Your team does the rest</li></ol></div>
 <div class="vs do"><canvas class="art vs-art" data-seed="7" data-dark aria-hidden="true"></canvas><span class="meta">An agent we build</span><h3 class="cond">Does the <em>work</em></h3>
  <ol aria-label="Agent steps" class="run"><li><b>1</b>Reads the request</li><li><b>2</b>Checks your calendar and CRM</li><li><b>3</b>Books the slot and logs it</li>
  <li class="ok"><b>4</b><span>Quote ready. Send it?</span><button type="button" class="approve" id="approve">Approve</button></li></ol>
  <button type="button" class="replay meta" id="replay">↻ Replay</button></div>
</div>
<div class="mcp">
 <div><h3 class="cond">What is MCP?</h3><p>A standard way for AI to securely use your business tools. We build the connection once, decide what the AI may do, and log every action.</p><p class="meta">Pick a tool to try it.</p></div>
 <div class="mcp-demo">
  <div class="mcp-d"><div class="box">AI agent</div><span class="arrow" aria-hidden="true">→</span><div class="gate" id="gate">MCP server<small>permissions and logs</small></div><span class="arrow" aria-hidden="true">→</span>
   <div class="tools" role="group" aria-label="Pick a tool"><button type="button" data-tool="crm">CRM</button><button type="button" data-tool="cal">Calendar</button><button type="button" data-tool="inv">Inventory</button><button type="button" data-tool="acc">Accounting</button></div></div>
  <div class="log" id="mcplog" aria-live="polite"><div class="ln muted">Waiting for a request…</div></div>
 </div>
</div>
</section></div>

<div class="chg-pin" id="chgpin"><div class="wrap chg-stick"><section class="sec" id="changes">
<div class="sec-top"><h2 class="h-lg cond" data-speed=".06">What <i>changes</i></h2>
 <div class="switch" role="group" aria-label="Show before or after"><button type="button" data-s="before" aria-pressed="false">Before</button><button type="button" data-s="after" aria-pressed="true">With us</button><i aria-hidden="true"></i></div></div>
<div class="ba2" data-state="after" id="ba2">
 <a href="call-agents.html" class="bx" data-speed="0"><span class="meta">Calls</span>
  <div class="screen"><div class="st before"><div class="row bad">✕ Missed call · 9:42 pm</div><div class="row bad">✕ Missed call · 7:15 am</div><div class="row bad">✕ Voicemail · not returned</div></div>
  <div class="st after"><div class="row good">✓ Booked · Thu 10:30</div><div class="row good">✓ Booked · Fri 2:00</div><div class="row good">✓ Lead summary added to CRM</div></div></div>
  <b><span class="t-before">Missed calls</span><span class="t-after">Booked appointments</span></b><span class="go">How call agents work</span></a>
 <a href="mcp.html" class="bx" data-speed=".05"><span class="meta">Tools</span>
  <div class="screen"><div class="st before"><div class="chipset scatter"><span>CRM</span><span>Sheets</span><span>Email</span><span>Invoices</span></div><div class="row bad">⧉ Copy… paste… copy… paste</div></div>
  <div class="st after"><div class="chipset joined"><span>CRM</span><span>Sheets</span><span>Email</span><span>Invoices</span></div><div class="row good">✓ Synced automatically</div></div></div>
  <b><span class="t-before">Copy-paste between tools</span><span class="t-after">Systems that talk</span></b><span class="go">How MCP and agents work</span></a>
 <a href="pos.html" class="bx" data-speed=".1"><span class="meta">Stock</span>
  <div class="screen"><div class="st before"><div class="kv"><span>POS</span><b>12</b></div><div class="kv"><span>Spreadsheet</span><b class="bad">17</b></div><div class="kv"><span>Website</span><b class="bad">In stock?</b></div></div>
  <div class="st after"><div class="kv"><span>POS</span><b>12</b></div><div class="kv"><span>Spreadsheet</span><b class="good">12</b></div><div class="kv"><span>Website</span><b class="good">12 ✓</b></div></div></div>
  <b><span class="t-before">Numbers that never match</span><span class="t-after">One set of numbers</span></b><span class="go">How POS setup works</span></a>
</div>
</section></div></div>

<section class="who" data-tone="dark" aria-labelledby="who-h"><div class="wrap">
<div class="sec-top"><h2 class="h-lg cond" id="who-h" data-speed=".06">Who we <i>help</i></h2><p class="aside">Small and mid-sized businesses where the day goes to calls, data entry and juggling tools. <a href="industries.html">See every industry</a></p></div>
<div class="strew">{"".join(f'<a class="shot s{i}" href="sample-{k}.html"><div class="seam" data-tilt style="--tint:{TINTS[i % len(TINTS)]}">{art(k)}{IND_OBJ[k]}<span class="slab">{n}</span></div></a>' for i,((k,_,n,*_),sp) in enumerate(zip(INDUSTRIES,[-.22,.16,-.32,.2,-.14,.28])))}
</div>
<div class="marq" aria-label="Also a good fit for"><div class="marq-in">{"".join(f'<span>{x}</span>' for x in MARQ*2)}</div></div>
</div></section>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond" data-speed=".06">Also <i>available</i></h2><p class="aside">Smaller pieces of work, on their own or alongside a bigger build.</p></div>
<div class="rows">
 <a class="rowlink" href="contact.html"><b>AI readiness audit</b><span>We look at how your week actually runs and hand you a short, ranked list of what to automate first.</span></a>
 <a class="rowlink" href="agentic-ai.html"><b>Workflow automation</b><span>Invoices, emails, data entry and reports that move on their own.</span></a>
 <a class="rowlink" href="contact.html"><b>Managed AI support</b><span>After launch we watch it, test it, keep costs in check and make updates.</span></a>
</div>
</section></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond" data-speed=".06">How we <i>work</i></h2><p class="aside">Short cycles, a demo every week or two, and updates in plain English. <a href="about.html#process">The full process</a></p></div>
<div class="stepper" id="stepper">
 <div class="st-tabs" role="tablist" aria-label="Steps">{"".join(f'<button type="button" role="tab" id="tab{i}" aria-controls="pan{i}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}"><span class="meta">0{i+1}</span>{t}</button>' for i,(t,_) in enumerate(STEPS))}<i class="st-bar" aria-hidden="true"></i></div>
 {"".join(f'<div class="st-pan" role="tabpanel" id="pan{i}" aria-labelledby="tab{i}"{"" if i==0 else " hidden"}><p class="lede">{d}</p><p class="gets">You get {g[0].lower()+g[1:]}.</p></div>' for i,((t,d),g) in enumerate(zip(STEPS,STEP_GETS)))}
</div>
</section></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond" data-speed=".06">Questions</h2><p class="aside">The ones we hear most. <a href="faq.html">Read the rest</a></p></div>
<div class="faq">{"".join(f'<details name="hq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q,a in (FAQ[0][1][:1]+FAQ[1][1][:3]+FAQ[0][1][2:3]))}</div>
</section></div>
{band()}''')

for s in SERVICES:
    tasks = "".join(f'<div><span class="tick" aria-hidden="true">✓</span><b>{escape(t)}</b><p>{escape(d)}</p></div>' for t,d in s["tasks"])
    flow = "".join(('<li class="you">' if i==s["you"] else '<li>')+f'<span>{i+1:02d}</span>{escape(x)}</li>' for i,x in enumerate(s["flow"]))
    tech = "".join(f'<div class="pair"><dt>{escape(a)}</dt><dd>{escape(b)}</dd></div>' for a,b in s["tech"])
    note = f'<p class="callout">{escape(s["note"])}</p>' if s.get("note") else ""
    i = SERVICES.index(s); nxt = SERVICES[(i+1) % len(SERVICES)]
    page(f'{s["slug"]}.html', f'{s["name"]} · {NAME}', s["line"], "services.html", f'''
<div class="wrap"><section class="phead">
<p class="crumbs meta"><a href="services.html">Services</a> / {s["name"]}</p>
<div class="txt"><h1 class="h-xl cond">{s["name"]}</h1><p class="lede">{escape(s["line"])}</p>
<div class="actions"><a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a><a class="cta ghost" href="#tech">Technical details</a></div></div>
<div class="card hero-card"><canvas class="art" data-seed="{SERVICES.index(s)*5+2}" aria-hidden="true"></canvas><div class="vis">{VIS[s["key"]]}</div></div>
</section>
<div style="padding-top:20px">{chips(s["slug"])}</div></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond">What it <i>handles</i></h2><p class="aside">{escape(s["intro"])}</p></div>
<div class="tgrid">{tasks}</div></section></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond">How it <i>works</i></h2></div>
<ol class="how">{flow}</ol>
{('<div style="margin-top:24px">'+note+'</div>') if note else ''}</section></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond">What you <i>get</i></h2><p class="aside">And what we need from you to get there.</p></div>
<div class="split2"><div><span class="meta">At handover</span><ul class="plain">{"".join(f"<li>{escape(x)}</li>" for x in SVC_MORE[s["slug"]]["gets"])}</ul></div>
<div><span class="meta">From you</span><ul class="plain">{"".join(f"<li>{escape(x)}</li>" for x in SVC_MORE[s["slug"]]["needs"])}</ul></div></div></section></div>

<div class="wrap"><section class="sec">
<div class="sec-top"><h2 class="h-lg cond">Good <i>questions</i></h2></div>
<div class="faq">{"".join(f'<details name="sq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q,a in SVC_MORE[s["slug"]]["qs"])}</div></section></div>

<div class="wrap" id="tech"><section class="sec">
<details class="tech"><summary><b>For technical teams</b><span class="meta">How it's built, in more detail</span></summary>
<dl class="in">{tech}</dl></details>
<p class="nextline">Read the <a href="technical.html">full technical overview</a>, or go on to <a href="{nxt["slug"]}.html">{nxt["name"]}</a>.</p>
</section></div>
''')

SVC = {s["slug"]: s for s in SERVICES}
def svc_links(slugs):
    return '<div class="chips">' + "".join(f'<a class="chip" href="{x}.html">{SVC[x]["name"]} →</a>' for x in slugs) + '</div>'
def acc(id_, group, num, title, sub, body, img=None):
    pic = f'<canvas class="art acc-img" data-seed="{len(id_)*3}" aria-hidden="true"></canvas>' if img else ""
    return f'''<details class="acc" id="{id_}" name="{group}"><summary><span class="meta">{num}</span><span class="acc-t"><b class="cond">{title}</b><span>{escape(sub)}</span></span><span class="acc-x" aria-hidden="true"></span></summary>
<div class="acc-body">{body}{pic}</div></details>'''

def feat(id_, group, i, title, sub, obj, body, extra=""):
    # one zigzag row: a tinted "product shot" with a small screen on it, the title beside it; opens in place
    return f'''<details class="acc feat{" flip" if i % 2 else ""}" id="{id_}" name="{group}"><summary>
<span class="ftile" data-tilt data-speed="{.08 if i % 2 else -.08}" style="--tint:{TINTS[i % len(TINTS)]}">{obj}</span>
<span class="ftext"><span class="fnum">{i+1:02d}</span><b class="ftitle">{title}</b><span class="fsub">{escape(sub)}</span>{extra}<span class="fopen"><span class="o">See how it works</span><span class="c">Close</span></span></span></summary>
<div class="acc-body">{body}</div></details>'''
SOL_OBJ = {
 "never-miss-a-lead": '<div class="obj"><span class="meta">Missed call · 9:42 pm</span><b>Called back, booked</b><span class="meta">Thu 10:30, added to CRM</span></div>',
 "smart-retail": '<div class="obj"><div class="kv"><span>Counter</span><b>12</b></div><div class="kv"><span>Website</span><b class="good">12 ✓</b></div><div class="kv"><span>Stockroom</span><b class="good">12 ✓</b></div></div>',
 "connected-business": '<div class="obj chat"><div class="bubble">What did we quote Acme last month?</div><div class="bubble r">Quote #212, sent Oct 3. Source: CRM</div></div>',
 "front-desk": '<div class="obj"><div class="kv"><span>Reminder</span><b class="good">Sent ✓</b></div><div class="kv"><span>Tue 9:00</span><b>Confirmed</b></div></div>',
 "paperwork": '<div class="obj"><span class="meta">Invoice from supplier</span><b>Draft entry ready</b><span class="pill">Approve</span></div>',
 "online-ordering": '<div class="obj"><span class="meta">Order #318 · pickup</span><b>Sent to the kitchen</b><span class="meta">Menu updated: 2 items sold out</span></div>',
 "support-desk": '<div class="obj chat"><div class="bubble">Can I return this after 30 days?</div><div class="bubble r">Up to 45 days with a receipt. Here is the policy.</div></div>',
}
SOL_DETAIL = {
 "never-miss-a-lead": dict(
  why="Calls go to voicemail after hours or when the team is busy. Website chats wait until someone checks. By the time anyone follows up, the lead has called someone else.",
  steps=[("A call or chat comes in","The call agent answers by phone and the chatbot answers on your website or WhatsApp, at any hour."),
         ("The agent qualifies it","It asks your questions, such as budget, timing and location, and books a time if the lead is a fit."),
         ("Your CRM is updated","A contact, a summary and the next step are added to the CRM automatically."),
         ("You approve the follow-up","The agent drafts the follow-up email or text and waits for your OK before sending.")],
  inc=[("call-agents","Answers and makes calls, books appointments"),("chatbots","Handles website and WhatsApp conversations"),("agentic-ai","Updates the CRM and drafts follow-ups")],
  fit="Real estate, clinics, home services and any business that lives on inbound calls."),
 "smart-retail": dict(
  why="Sales happen at the counter, stock is counted in a spreadsheet, and the website shows items that sold out yesterday. Nobody trusts the numbers.",
  steps=[("A sale rings up","The POS records the sale and the items sold."),
         ("Stock updates itself","Inventory drops in real time, with alerts when something runs low."),
         ("One dashboard","Sales, stock and best sellers are in one view on any device."),
         ("The chatbot knows stock","Customers asking “do you have this?” get a live answer.")],
  inc=[("pos","Chooses, installs and connects the POS"),("web-apps","Builds the sales and stock dashboard"),("chatbots","Answers product and stock questions")],
  fit="Shops, cafés and multi-location retailers."),
 "connected-business": dict(
  why="Staff jump between the CRM, email, shared drives and a ticket system to answer one question. Knowledge lives in people's heads.",
  steps=[("Someone asks a question","For example: “What did we quote Acme last month?”"),
         ("The agent searches your tools","It uses MCP connections to check the CRM, documents and tickets it's allowed to see."),
         ("You get an answer with sources","A short answer, with links to where it came from."),
         ("Actions need approval","If it needs to change something, it asks first and logs the action.")],
  inc=[("mcp","Securely connects AI to your tools"),("agentic-ai","Runs the internal assistant and its tasks"),("chatbots","Gives staff a simple chat window")],
  fit="Teams of 10 or more using several systems every day."),
 "front-desk": dict(
  why="Your front desk spends the day on the phone booking, moving and confirming appointments, while customers in front of them wait.",
  steps=[("A customer calls or messages","The call agent or chatbot picks up at any hour."),
         ("The slot is booked","It checks your calendar live, books, and confirms by text."),
         ("Reminders go out","Customers get a reminder before the visit, with an easy way to reschedule."),
         ("Staff handle the rest","Anything unusual is passed to a person with a short summary.")],
  inc=[("call-agents","Answers calls and books appointments"),("chatbots","Takes bookings in chat and WhatsApp"),("agentic-ai","Sends reminders and keeps the calendar tidy")],
  fit="Clinics, salons, repair shops and other appointment-based businesses."),
 "paperwork": dict(
  why="Invoices arrive by email, someone types them into the accounting tool, and month-end reports take days to pull together.",
  steps=[("A document arrives","An invoice, order or email lands in a shared inbox."),
         ("The agent reads and files it","It pulls out the key details and saves the file in the right place."),
         ("It drafts the entry","A draft entry is prepared in your accounting or CRM tool."),
         ("You approve","Nothing is posted until you, or someone you choose, approves it.")],
  inc=[("agentic-ai","Reads documents and drafts the entries"),("mcp","Connects securely to your accounting and storage tools"),("web-apps","A simple review screen for approvals")],
  fit="Service businesses, wholesalers and any team doing repeat admin."),
 "online-ordering": dict(
  why="Orders come by phone and get written down wrong, the website menu is out of date, and customers keep calling to ask where their order is.",
  steps=[("A customer orders online","From your website or app, with your live menu and prices."),
         ("The order lands in the POS","No retyping, so it goes straight to the counter or kitchen."),
         ("Stock and menu update","Sold-out items are hidden automatically."),
         ("Order status in chat","Customers check their order in chat instead of calling.")],
  inc=[("web-apps","Builds the ordering site or app"),("pos","Connects orders to your POS"),("chatbots","Answers order status questions")],
  fit="Restaurants, cafés, bakeries and shops with pickup or delivery."),
 "support-desk": dict(
  why="Your team answers the same questions about hours, returns and orders all day, and customers wait when everyone is busy.",
  steps=[("A customer asks","On your website, WhatsApp or in your app."),
         ("The bot answers from your documents","It uses your policies and live data, not guesses."),
         ("Hard questions go to staff","With the full conversation, so nobody has to repeat themselves."),
         ("It gets better over time","We review unanswered questions and update its knowledge regularly.")],
  inc=[("chatbots","Answers customers on every channel"),("agentic-ai","Looks up orders and account details"),("mcp","Connects to your help desk and order systems")],
  fit="E-commerce, subscription and service businesses with steady support volume."),
}
svcs = ""
for i, x in enumerate(SERVICES):
    mo = SVC_MORE[x["slug"]]
    svcs += f'''<details class="acc srow" id="s-{x["slug"]}" name="svc"><summary><span class="snum">{i+1:02d}</span><b class="sname">{x["name"]}</b><span class="sline">{escape(x["line"])}</span><span class="splus" aria-hidden="true"></span><span class="sprev" aria-hidden="true" style="--tint:{TINTS[i % len(TINTS)]}">{mo["obj"]}</span></summary>
<div class="acc-body"><span class="ftile" style="--tint:{TINTS[i % len(TINTS)]}">{mo["obj"]}</span>''' + f'''
<div class="acc-col"><span class="meta">What it is</span><p class="acc-p">{escape(x["intro"])}</p>
<span class="meta">What it handles</span><ul class="acc-list">{"".join(f"<li>{escape(t)}</li>" for t,_ in x["tasks"])}</ul></div>
<div class="acc-col"><span class="meta">You get</span><ul class="acc-list">{"".join(f"<li>{escape(t)}</li>" for t in mo["gets"])}</ul>
<a class="cta sgo" href="{x["slug"]}.html">The full {x["name"]} page <span aria-hidden="true">→</span></a></div></div></details>'''
page("services.html", f"Services · {NAME}", "Agents, MCP, call agents, chatbots, POS and web and apps.", "services.html", f'''
<section class="sdark" data-tone="dark"><div class="wrap"><div class="dhero"><h1 class="h-xl cond">What we <i>build</i></h1>
<p class="lede">Six services, used on their own or together. Open one for the short version, or go to its page for everything.</p></div>
<div class="slist">{svcs}</div></div></section>
<div class="wrap">
<section class="sec snext"><h2 class="h-lg cond">Not sure which <i>one?</i></h2><p class="lede">Most businesses need two or three working together.</p>
<div class="actions"><a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a><a class="cta ghost" href="solutions.html">See sample solutions</a></div></section></div>''')

sols = ""
for i, o in enumerate(SOLUTIONS):
    d = SOL_DETAIL[o["slug"]]
    steps_html = "".join(f'<li><b>{escape(t)}</b><span>{escape(x)}</span></li>' for t, x in d["steps"])
    inc_html = "".join(f'<a href="{sl}.html"><b>{SVC[sl]["name"]}</b><span>{escape(x)}</span><i aria-hidden="true">→</i></a>' for sl, x in d["inc"])
    flow_html = '<span class="mflow">' + "".join(f'<span{" class=hot" if j == o["hot"] else ""}>{escape(x)}</span>' for j, x in enumerate(o["flow"])) + '</span>'
    chips = '<span class="mchips">' + "".join(f'<span>{SVC[sl]["name"]}</span>' for sl, _ in d["inc"]) + '</span>'
    tile = art(o["slug"]) + SOL_OBJ[o["slug"]] + f'<span class="tbadge">✓ {escape(o["flow"][-1])}</span><span class="tsample">Sample</span>'
    sols += feat(o["slug"], "sol", i, o["name"], o["problem"], tile, extra=flow_html + chips, body=f'''
<div class="acc-col"><span class="meta">What's going wrong</span><p class="acc-p">{escape(d["why"])}</p>
<span class="meta">How it works</span><ol class="acc-steps">{steps_html}</ol></div>
<div class="acc-col"><div class="vis acc-vis">{sol_vis(o)}</div>
<span class="meta">What's included</span><div class="acc-inc">{inc_html}</div>
<span class="meta">Good fit for</span><p class="acc-p">{escape(d["fit"])}</p>
<span class="meta">Where we'd start</span><p class="acc-p">{escape(SOL_MORE[o["slug"]][0])}</p>
<span class="meta">What we'd need from you</span><p class="acc-p">{escape(SOL_MORE[o["slug"]][1])}</p>
<p class="acc-note">Sample solution. A concept of what we can build, not a past project.</p></div>''')
page("solutions.html", f"Sample solutions · {NAME}", "How our services combine to solve common problems.", "solutions.html", f'''
<section class="dhero" data-tone="dark"><div class="wrap"><h1 class="h-xl cond">Sample <i>solutions</i></h1>
<p class="lede">Common problems, and how our services fit together to fix them. Open one to see it step by step. These are examples of what we can build, not past projects.</p></div></section>
<div class="wrap"><section class="feats">{sols}</section></div>''')

IND_DETAIL = {
 "retail":"Most stores run sales, stock and online orders in separate places. We connect them so the counter, the website and the stockroom agree.",
 "restaurants":"Phones ring during the rush and the same questions come in all day. We take bookings and answer questions so staff can focus on guests.",
 "clinics":"Front desks spend hours on scheduling and reminders. We automate the routine booking work and always hand clinical questions to your staff.",
 "real-estate":"Leads arrive from many sources at all hours. We make sure every one is answered, qualified and followed up while it's still warm.",
 "services":"Quotes, scheduling and invoices pile up after the real work is done. We take care of the paperwork steps and leave the decisions to you.",
 "startups":"Small teams need to ship fast. We build the product, the internal tools and the AI features, in short cycles with regular demos.",
}
inds = ""
for k, (slug, a, b, c, tasks, svcs) in enumerate(INDUSTRIES):
    svc_html = "".join(f'<a href="{x}.html"><b>{SVC[x]["name"]}</b><span>{escape(SVC[x]["line"])}</span><i aria-hidden="true">→</i></a>' for x in svcs)
    inds += f'''<details class="acc icard" id="{slug}" name="ind"><summary><span class="ftile" data-tilt style="--tint:{TINTS[k % len(TINTS)]}">{art(slug)}{IND_OBJ[slug]}<span class="tbadge">✓ {escape(tasks[0])}</span></span><span class="itext"><b class="ititle">{b}</b><span class="fsub">{escape(c)}</span><span class="mchips">{"".join(f'<span>{SVC[x]["short"]}</span>' for x in svcs)}</span></span><span class="splus" aria-hidden="true"></span></summary>
<div class="acc-body">''' + f'''
<div class="acc-col"><span class="meta">The day-to-day</span><p class="acc-p">{escape(IND_DETAIL[slug])}</p>
<span class="meta">What we could handle</span><ul class="acc-list">{"".join(f"<li>{escape(t)}</li>" for t in tasks)}</ul></div>
<div class="acc-col"><span class="meta">Services that fit</span><div class="acc-inc">{svc_html}</div>
<span class="meta">Sample solutions</span><div class="acc-inc">{"".join(f'<a href="solutions.html#{x["slug"]}"><b>{x["name"]}</b><span>{escape(x["problem"])}</span></a>' for x in SOLUTIONS if x["slug"] in IND_MORE[slug][0])}</div>
<span class="meta">A question we often hear</span>{"".join(f'<p class="acc-p"><b>{escape(q)}</b> {escape(a)}</p>' for q,a in IND_MORE[slug][1])}<a class="cta ghost sday" href="sample-{slug}.html">See a sample day <span aria-hidden="true">→</span></a></div></div></details>'''
page("industries.html", f"Industries · {NAME}", "Businesses we can help.", "industries.html", f'''
<section class="dhero ihero"><div class="wrap"><h1 class="h-xl cond">Who we <i>help</i></h1>
<p class="lede">Small and mid-sized businesses where the day goes to calls, data entry and juggling tools. Find yours and open it to see what we would take on.</p></div></section>
<div class="wrap"><section class="igrid">{inds}</section></div>''')

steps = "".join(f'<div class="stp"><h3>{t}</h3><p>{d}</p></div>' for t,d in STEPS)


BELIEFS = [("Problem first.","We start with what eats your week, then choose the technology. Sometimes the answer is smaller than you expect."),
 ("You stay in charge.","Our agents ask before anything important goes out: a quote, a refund, an email to a customer."),
 ("Plain English.","No jargon in calls, documents or updates. If something is technical, we explain it or keep it out of your way."),
 ("Small, then bigger.","We ship one useful piece first, show it working, and grow from there.")]
page("about.html", f"About · {NAME}", "Who we are.", "about.html", f'''
<section class="dhero" data-tone="dark"><div class="wrap"><h1 class="h-xl cond">We build AI that does the <i>work.</i></h1>
<p class="lede">For small and mid-sized businesses without an IT team. Agents, chatbots, call agents and the software around them, connected to the tools you already use.</p>
<p class="meta">Based in the United States, working with businesses across the US.</p></div></section>
<div class="wrap"><section class="sec"><div class="sec-top"><h2 class="h-lg cond">How we <i>think</i></h2></div>
<div class="beliefs4">{"".join(f'<div class="belief4"><span class="pnum">0{k+1}</span><b>{t}</b><p>{d}</p></div>' for k,(t,d) in enumerate(BELIEFS))}</div></section>
<section class="sec" id="process"><div class="sec-top"><h2 class="h-lg cond">How a project <i>runs</i></h2><p class="aside">Five steps. Nothing is built until you agree the scope. Open a step to see who does what.</p></div>
{process_html()}</section>
<section class="sec wont"><div class="sec-top"><h2 class="h-lg cond">What we <i>won't</i> do</h2></div>
<ul class="wontl">{"".join(f'<li><b>{t}</b><span>{d}</span></li>' for t,d in WONT)}</ul></section>
<section class="sec"><div class="sec-top"><h2 class="h-lg cond">Who's <i>behind it</i></h2></div>
<div class="founder"><div class="fphoto ph" aria-label="Photo to come">Photo</div>
<div><b class="ph">[NAME]</b><span class="meta ph">[ROLE]</span><p class="ph">[One or two lines on why you started this, in your own words.]</p></div></div>
<p class="nextline">Want to talk it through? <a {BOOK_ATTR}>Book a consultation</a>.</p></section></div>''')

faq = "".join(f'<h2>{g}</h2>' + "".join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q,a in items) for g,items in FAQ)
page("faq.html", f"FAQ · {NAME}", "Common questions.", "faq.html", f'''
<div class="wrap"><section class="phead solo"><div class="txt"><h1 class="h-xl cond">Questions</h1>
<p class="lede">If yours isn't here, ask us on a call. Technical readers can see the <a href="technical.html">technical overview</a>.</p></div></section>
<section class="sec faq" style="padding-top:8px;border-top:0">{faq}</section></div>''')

tech = "".join(f'<div class="pair"><dt>{escape(a)}</dt><dd>{escape(b) if not b.startswith("[") else "<span class=ph>"+escape(b)+"</span>"}</dd></div>' for a,b in TECH)
svc_tech = "".join(f'<a class="tile" href="{s["slug"]}.html#tech"><h3>{s["name"]}</h3><p>{escape(s["tech"][0][1])}</p></a>' for s in SERVICES)
page("technical.html", f"Technical overview · {NAME}", "How we build agents, MCP servers and integrations.", "technical.html", f'''
<div class="wrap"><section class="phead solo"><div class="txt"><h1 class="h-xl cond">Technical overview</h1>
<p class="lede">For IT leads and developers: how we build, connect and secure what we deliver.</p></div></section>
<section class="sec" style="padding-top:40px"><details class="tech" open><summary><b>How we build</b><span class="meta">Overview</span></summary><dl class="in">{tech}</dl></details></section>
<section class="sec"><div class="sec-top"><h2 class="h-lg cond">By service</h2></div><div class="grid3">{svc_tech}</div></section>{tools_section()}</div>''')

page("contact.html", f"Contact · {NAME}", "Book a consultation.", "contact.html", f'''
<div class="wrap"><section class="phead"><div class="txt"><h1 class="h-xl cond">Let's <em>talk.</em></h1>
<p class="lede">Tell us what eats your week. We'll suggest the first task worth handing off.</p>
<div class="actions"><a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a></div></div>
<dl class="contact-list" id="contact"><dt>Email</dt><dd><a href="mailto:{EMAIL}?subject=Hello%20Taskwright">Send us an email</a></dd><dt>Phone</dt><dd><a href="tel:{PHONE_TEL}">{PHONE}</a></dd><dt>Booking</dt><dd><a {BOOK_ATTR}>Pick a time on Google Calendar</a></dd><dt>Based in</dt><dd>United States</dd></dl>
</section></div>''')

# ---- sample scenario pages (one per industry; data in samples.py) ----
from samples import SAMPLES
for slug, d in SAMPLES.items():
    nm = next(n for k,_,n,*_ in INDUSTRIES if k == slug)
    mo = "".join(f'''<div class="mo"><div class="mo-time"><b>{t}</b><span>{ap}</span></div>
<div class="mo-cards"><div class="mo-before"><span class="mo-tag">Before</span><h3>{h}</h3><p>{b}</p></div>
<div class="mo-after"><span class="mo-tag on">With us</span><div class="mo-vis">{vis}</div><p>{a}</p></div></div></div>''' for t,ap,h,b,vis,a in d["moments"])
    bld = "".join(f'<a class="sb-tile" href="{sv}.html">{icon(ic)}<b>{n}</b><p>{x}</p></a>' for sv,ic,n,x in d["build"])
    facts = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a,b in d["facts"])
    keep = "".join(f"<li>{k}</li>" for k in d["keep"])
    start = "".join(f'<div class="ss"><b>{a}</b><p>{b}</p></div>' for a,b in d["start"])
    note = f'<p class="sc-note">{d["note"]}</p>' if d["note"] else ""
    others = "".join(f'<a href="sample-{k}.html">{n}</a>' for k,_,n,*_ in INDUSTRIES if k != slug)
    page(f"sample-{slug}.html", f"Sample day: {nm} · {NAME}", f"A sample day at a {nm.lower()} business, before and with AI that does the work.", "industries.html", f'''
<section class="sc-hero"><div class="wrap"><a class="sc-back" href="industries.html#{slug}">← {nm}</a>
<span class="sc-badge">Sample scenario · not a real client</span>
<h1 class="h-xl cond">{d["title"][0]} <i>{d["title"][1]}</i></h1>
<p class="lede">{d["lede"]}</p><div class="sc-facts">{facts}</div></div></section>
<div class="wrap">
<section class="sec"><div class="sec-top"><h2 class="h-lg cond">The <i>day</i></h2><p class="aside">Five moments, before and with us. Scroll to see each one change.</p></div><div class="mos">{mo}</div></section>
<section class="sec"><div class="sec-top"><h2 class="h-lg cond">What we\u2019d <i>build</i></h2></div><div class="sb">{bld}</div></section>
<section class="sec sc-two"><div><h2 class="h-lg cond">Stays with <i>your team</i></h2><ul class="keep">{keep}</ul></div>
<div><h2 class="h-lg cond">How we\u2019d <i>start</i></h2><div class="sts">{start}</div>{note}</div></section>
<section class="sec sc-cta"><p>{d["cta"]}</p><a class="cta" {BOOK_ATTR}>Book a consultation <span aria-hidden="true">→</span></a></section>
<nav class="sc-more" aria-label="Other sample days"><span class="meta">Other sample days</span>{others}</nav></div>''')

print("built", len(list(OUT.glob("*.html"))), "pages")
