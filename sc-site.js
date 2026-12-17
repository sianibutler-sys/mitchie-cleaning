/* Siani Creates "Behind the scenes" settings for the Mitchie Cleaning concept. Standard shape: see bts.js.
   Per-page details (window.SC_PAGE) are written into each page by scripts/build.py. */
window.SC_SITE = {
  logo: "assets/siani-creates-logo.png",
  domain: "mitchiecleaning.com",
  // the panel wears Mitchie's colors: navy and gold from the towers, blue from the ring. Every pair checked for AA.
  theme: { accent: "#0A63A8", dark: "#0E1B33", ink: "#0E1B33", surface: "#FFFFFF", muted: "#4A5468", tint: "#F1EDE4",
    pill: "#0E1B33", pillInk: "#FFFFFF", dot: "#F5B800", onDarkAccent: "#F5B800", onDarkMuted: "#C9D3E3" },
  oldHost: "mitchiecleaning.com",
  kind: "concept",
  checked: "Live details come from mitchiecleaning.com, your Google listing, Thumbtack, Instagram and TikTok, checked December 10, 2026. Today numbers were measured on mitchiecleaning.com that day.",
  shareNote: "Today's previews use the title, description and image each page shares on mitchiecleaning.com. New previews read this page's own tags, so what you see here is what Google, iMessage and Facebook get.",

  a11y: {
    pairs: [
      ["None of your four pages has a main heading. Every heading starts at level 2, so a screen reader can't tell what a page is about.", "Every page has one main heading, with its sections in order underneath."],
      ["Your home page slideshow holds 110 photos and the page has 116 in all. Not one is described: 5 read as Picture and the rest say nothing.", "Every photo says what it shows. Decorative shapes are skipped on purpose, so nobody hears clutter."],
      ["Your phone number appears on every page, 0 times as a link. On a phone, people copy it by hand.", "Every number taps to call, and a call bar stays in reach on phones."],
      ["A Join Our List pop-up covers the Product and Contact pages before anyone can read them.", "Nothing interrupts. The sign-up stays as a labeled form above the footer, and the four doors are plain links, first in line after the headline."],
      ["Required fields on the contact form are marked with an asterisk only.", "Required fields say required in words, and a missing answer is named before anything sends."],
      ["No skip link, so keyboard users tab through the whole menu on every page.", "Skip to content is the first thing on every page, and every button shows where you are."]
    ],
    scan: "axe-core (WCAG 2.2 AA: wcag2a, wcag2aa, wcag21aa, wcag22aa) found 0 issues on all 10 pages at 1440px and 390px wide, December 10, 2026, with the menu, form errors and this panel open. Then checked by keyboard.",
    href: "accessibility.html"
  },

  build: {
    start: "Everything here is a starting point. This concept runs from copies of your own words, prices and photos, taken from mitchiecleaning.com, your Google listing, Thumbtack, Instagram and TikTok, so you can click through it today. At launch the same pages read from a Google Sheet in your name, and estimate requests land in your own inbox. Your words, prices and photos stay yours. Layout, order and design are mine to change with you.",
    flow: [
      { h: "How it runs, moment by moment", sub: "What happens behind the page at the moments that bring you work.",
        cards: [
          ["Someone taps the link in your Instagram or TikTok bio", "Your 32.7K Instagram and 75K TikTok followers land on four doors: My home, My business, A free estimate and I'm already a client. Each opens its own page. Pages come ready-made from Cloudflare's network close to the reader, so they open fast inside the Instagram app on a phone."],
          ["A homeowner wants a price", "Your four packages show their starting prices up front. Request Gold opens the estimate form with Gold already picked. They add bedrooms, pets and up to 6 photos, and you get everything you'd ask on a first call in one message."],
          ["A property manager needs a walk-through", "The business form asks the type of space and how often. You can tell a business request from a home request at a glance, before you call back."],
          ["A regular wants to book again or pay", "The I'm already a client door opens one page with two buttons: Book a cleaning and Pay a balance. Each opens the tool you already use, so there's no new system for you or your clients to learn."],
          ["Someone needs you tonight", "Your number taps to call on every page, with a call bar on phones. Open 24/7 sits next to it everywhere."],
          ["You change a price or add a service", "You change one row in your Site Manager sheet. The next person who opens the page sees it. No logins to a page builder, no layouts to fix."],
          ["Something goes wrong", "Every change to the site is saved with its date, so any page can go back to yesterday's version in minutes. There's no platform underneath to update, so nothing breaks overnight."]
        ] }
    ],
    run: [
      ["Your accounts, your files", "The site lives in a GitHub account in your name and is served by a Cloudflare account in your name. If we ever stop working together, all of it stays with you and keeps running."],
      ["Your prices and services in one Sheet", "Packages, add-ons, services, reviews, your phone and email, your service area, posts and links sit in one Google Sheet you own. You edit them and add to them there."],
      ["Your requests in one inbox", "Every estimate request goes to the Mitchie Inbox, a private Google Sheet only you can open, and to your email at the same moment."],
      ["Your domain and email stay put", "mitchiecleaning.com moves to your Cloudflare account at cost. service@mitchiecleaning.com keeps working as it does today."],
      ["Who owns what", "Your name, logo, photos and words are always yours. This concept's design and code stay mine until a build is paid in full. After that, the rights I hold in your finished site are yours, I keep the reusable tools behind it, and you get a permanent license to use the ones in your site. My Siani Creates credit stays in your footer, and you can remove it for a one-time fee. Everything is spelled out in your service agreement before you sign."]
    ],
    updates: {
      sub: "You run the site from one Google Sheet called Site Manager. Change a cell to edit something, add a row to add something, and the site shows it the next time a page opens. No logins, no page builder, nothing to publish. On every page, the This page tab names the Sheet tab behind it.",
      tabsCap: "What you can do in each tab",
      tabs: [
        ["Packages", "Prices, what each one includes, the Most booked flag, or hide one for a season", "A new package, as a new row"],
        ["Add-ons", "Prices and wording", "A new add-on, next to dishes and pets"],
        ["Services", "How each kind of space is described", "A new kind of space you clean"],
        ["Reviews", "Which ones show, and in what order", "A new review: paste the words, first name and last initial"],
        ["Posts", "Which TikToks and Instagram posts lead", "A new post, by pasting its link"],
        ["Contact", "Your phone, email and hours", "A second number, if you add a line"],
        ["Service area", "Towns and states you list", "A new town or state"],
        ["Links", "Your booking and payment links, any time you switch tools", "A new way to pay"]
      ],
      note: "Rather not do it yourself? A care plan from $50 a month means I make the updates for you. New pages, new photos for the before-and-after and layout or design changes are scoped by project and priced before any work starts. In this concept, the Packages and Links tabs are already wired to read from a Sheet. The rest connect when your Site Manager is set up at launch.",
      beat: "Change A Cell. Save It. It's Live."
    },
    who: {
      sub: "Set up around how you run Mitchie today.",
      cols: [
        { label: "You", items: ["Prices, packages and add-ons", "Services, hours and service area", "Your booking and payment links", "Posts and highlights"] },
        { label: "Whoever answers your requests", items: ["Reading the Mitchie Inbox", "Marking each request Called, Booked or Not a fit", "Calling back within 24 hours"] },
        { label: "Your crew", items: ["Nothing new. The site never asks them to log in"] },
        { label: "Me, when you need it", items: ["Your Sheet updates, if you're on a care plan", "New before and after pairs", "New pages and sections, scoped by project", "Design changes", "Anything that breaks"] }
      ]
    },
    mid: [
      { h: "What stays the same", cls: "sc-same", items: ["Your email, service@mitchiecleaning.com, and your phone number", "Your email list sign-up, minus the pop-up", "Your Instagram, TikTok and Facebook", "Your Google listing and its 191 reviews", "How you take payment, cash or PayPal or whatever you use", "Your domain, mitchiecleaning.com"] },
      { h: "What you stop doing", cls: "sc-new", items: ["Answering how much over and over. Starting prices are on the page", "Asking the same first questions on every call. The form already did", "Fixing layouts in a page builder", "Paying for a site plan every year"] }
    ],
    costs: {
      rows: [
        ["Hosting, security certificate, global speed", "Cloudflare Pages, free plan. Unlimited visitors", "$0"],
        ["Estimate requests to your inbox and email", "Google Sheets and Apps Script. Up to 100 emails a day on a free Google account, 1,500 on Google Workspace", "$0"],
        ["Confirmation emails", "Resend, Free plan: 3,000 emails a month, up to 100 a day, sent from your own domain once it's verified. Pro is $20 a month for 50,000, only if you ever outgrow it", "$0"],
        ["Site Manager sheet", "Google Sheets", "$0"],
        ["Your TikToks and Instagram on the site", "TikTok's own player and Instagram's free feed", "$0"],
        ["Design, build and setup", "Siani Creates, one build fee. A build like this typically starts at $1,500, and yours is $600 through On the House, paid $300 at signing and $300 at launch. I also barter service for service, so if you'd like to trade cleaning for part of it, tick the box when you accept and we'll talk it through", "$600 once"],
        ["Your domain name, moved to Cloudflare", "Cloudflare Registrar, at cost with no markup. Moving it adds a year to what you have", "$11.17 a year"],
        ["Your email", "service@mitchiecleaning.com keeps working. Its settings move with the domain", "No change"],
        ["Booking and payments", "The tools you already use, or Square's free plan if you'd like one place for cards. Cash costs nothing. PayPal Checkout keeps 3.49% + 49¢ per payment. Square keeps 2.6% + 15¢ in person and 3.3% + 30¢ online or by invoice", "Their fees, per payment"],
        ["If you'd rather I keep it up for you", "Optional care plan: I make your Sheet updates, keep the site running and check it after changes. Cancel any time", "From $50 a month"],
        ["Major changes later", "New pages, new sections and redesigns, scoped as their own project and priced before any work starts", "Scoped by project"]
      ],
      total: ["To run, after the build", "$11.17 a year", "Payment fees come only from the tool a client pays through, on that payment. Limits above the free plans: Google's daily email cap above, and Cloudflare Pages' 500 site updates a month, far past what a cleaning site needs."]
    },
    own: {
      beat: "Pay Once. Own It. Keep It.",
      p: "Your site is written in code from scratch, around how Mitchie works. There's no platform underneath it, so there's no yearly plan to keep paying and no template to outgrow. The domain is the one thing that renews.",
      table: {
        caption: "Keeping a site on your own domain, over time",
        head: ["", "1 year", "5 years", "10 years"],
        rows: [
          { cells: ["Weebly Personal", "$120", "$600", "$1,200"], small: "The lowest Weebly plan that connects your own domain" },
          { cells: ["Weebly Performance", "$312", "$1,560", "$3,120"], small: "Weebly's plan for selling online" },
          { cells: ["This build", "$611", "$656", "$712"], small: "$600 once, then $11.17 a year for the domain", you: true }
        ]
      },
      p2: "Your current site runs on Weebly. Your domain renews separately today through Squarespace Domains, next on July 12, 2027. Squarespace only registers the address. It has nothing to do with Square or how you get paid.",
      fine: "Weebly prices are its published yearly rates, checked December 4, 2026, before any domain or card fees, held flat. The domain is Cloudflare's at-cost .com price, and registry prices can change. PayPal fees from PayPal's US merchant fees page dated November 23, 2026. Square fees from squareup.com, checked December 4, 2026."
    },
    sections: [
      { h: "Your proposal", sub: "Everything this concept would take to become your real site: what you get, every running cost and payment fee, the terms, and a place to say yes. $600, with bartering open to talk about.",
        links: [["Read your proposal and accept online", "https://sianicreates.com/p/mitchie-bkiv9n/", "Accepting isn't binding. A short kickoff form follows, and nothing starts until we both sign."]] },
      { h: "Confirmation emails", sub: "Every form on the site answers back in your name, the moment it's sent, in the same navy, gold and work-order look as the site. They go out through Resend from your own address, and replies come straight to you. These four are drawn from the real templates, with sample details. Tap one to see it in full.",
        shots: [
          { src: "assets/emails/estimate.jpg", t: "Estimate request", c: "To the customer. Repeats what they sent, so they can spot a typo, and lays out the next three steps.", alt: "Email titled We got your estimate request. It reads Got it, Jordan, says Nasaa will answer within 24 hours by text, lists the request as a work order, then numbers three next steps." },
          { src: "assets/emails/alert.jpg", t: "Your new-request alert", c: "To you. Every detail on one screen, with a button to your Inbox. Hit reply to answer the customer.", alt: "Email titled New estimate: Jordan Ellis, Paoli PA. A work order lists name, how to reach them, address, size, pets, photos and notes, with an Open the Inbox button." },
          { src: "assets/emails/consult.jpg", t: "Consulting request", c: "To the person asking. Confirms what they want help with and how to get ready for Zoom.", alt: "Email titled Your consulting request is in. It thanks Tasha, lists where she is and what she wants help with, then three ways to get ready." },
          { src: "assets/emails/list.jpg", t: "Joined the list", c: "To new subscribers. Says what they'll get, links to your packages and has a one-tap way to leave.", alt: "Email titled You're on the Mitchie list. It welcomes Renee, lists openings, deals and gifts, with a See packages button and a link to leave the list." }
        ],
        note: "Words in these are mine for you to change, like everything else. Sample names and addresses are made up." },
      { h: "How we'd move", sub: "Your live site stays up the whole time.", cards: [
          ["Say yes", "Accept your proposal online, then sign the service agreement and pay the first $300. Open to bartering cleaning for part of it? Tick the box when you accept, and we'll talk it through."],
          ["Build on a private address", "This concept is that first step. The full site gets built the same way, with your Sheet and inbox connected."],
          ["You check everything", "You click through every page, price and button, and send a test request to yourself, before anything changes."],
          ["Switch on a quiet day", "Pointing mitchiecleaning.com to the new site takes minutes. Your email keeps working. If anything's wrong, we switch back the same day."],
          ["Cancel Weebly last", "Once you're happy, cancel the Weebly plan. If anything still runs through your Square store, we move it first."]
        ] },
      { h: "Booking and payments, your way", sub: "The site points to whatever you use. Three common setups, depending on how you run it.", cards: [
          ["Keep it simple", "Book a cleaning opens a text or call to you. Pay a balance opens your PayPal link. Nothing new to sign up for."],
          ["Square, my suggestion", "Your site already runs on Weebly, which is part of Square. Square's free plan has no monthly fee and takes cards in person, online and by invoice, and Square Appointments has a free plan for booking. Both links drop straight in."],
          ["A booking tool you already like", "Any tool with a public booking link works the same way. Paste the link once in the Links tab."]
        ] },
      { h: "What I found on mitchiecleaning.com", sub: "Each one is fixed in this concept. Measured December 10, 2026.", cls: "sc-iss", items: [
          "0 main headings across your 4 pages",
          "0 of 116 photos on your home page are described for screen readers",
          "0 tap-to-call links, though your number appears on every page",
          "No search description on any page, so Google picks its own text",
          "Your About and Contact pages share a thin divider line as their picture when the link is texted or posted",
          "Two phone numbers: 800-613-7738 on most pages, 800-963-0225 on About. Paoli is spelled Paolo there too",
          "Your packages sit under Product with an Add to Cart button for an item marked unavailable, and Maintenance is missing from its menu",
          "A Join Our List pop-up covers the Product and Contact pages. The sign-up stays here as a form above the footer"
        ] }
    ],
    note: "Forms and booking buttons in this concept are demos and send nothing. Costs checked December 4 and 10, 2026.",
    proposal: { href: "https://sianicreates.com/p/mitchie-bkiv9n/", label: "Your proposal", text: "Everything it takes to make this your site, for $600. Open to bartering, too.", btn: "Read it and accept" },
    cta: "Like what you see? Read your proposal and accept online.",
    ctaHref: "https://sianicreates.com/p/mitchie-bkiv9n/#accept"
  }
};
