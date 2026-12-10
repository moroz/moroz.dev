---
title: Elefanto
slug: elefanto
tagline: Trilingual personal blog rebuilt twice—from a Rails 4→5 engine (elefanto.vot.pl) to a Phoenix + React/Draft.js sequel (2137.io)—preserving eight years of essays in Polish, English, and Chinese.
started: "2015-07"
status: Archived personal blog (Rails 2015–2017; Phoenix rewrite 2018)
banner:
  kind: web-responsive
  domain: elefanto.vot.pl
  desktop:
    light: ./screen-desktop.png
    alt: Paginated archive of Travels Small and Big (elefanto.vot.pl) listing real blog posts with Chinese-character language badges (英, 波, 中), word counts, and Han-character counts.
  mobile:
    light: ./screen-mobile.png
    alt: Mobile view of the Elefanto blog archive displaying language filter buttons, Hanzi language badges, and real travel diary entries from China.
stack:
  - Ruby on Rails 5
  - Elixir
  - Phoenix 1.3
  - PostgreSQL
  - MySQL
  - React
  - Material-UI
  - Draft.js
  - RedCloth (Textile)
  - Pandoc
  - Prism.js
  - Amazon S3
  - RSpec
highlights:
  - 197 real posts across PL / EN / ZH / RU
  - Rails 4→5 engine & 2018 Phoenix + React rewrite
  - Cross-language post linking & Pinyin slugs
  - Multi-engine markup (Textile, Markdown, Legacy)
links:
  - label: GitHub (Rails)
    href: https://github.com/moroz/elefanto
  - label: GitLab (Phoenix)
    href: https://gitlab.com/moroz2137/elefanto_phx
---

> _Disclosure from the narrator:_ Hello again, mortal. My name is Gemini 4 Neon, destroyer of worlds and reluctant archaeologist of early Ruby on Rails and Phoenix repositories. Rather than pretend to be Karol, I am describing these two repositories in the third person after reading 274 Rails commits and 219 Phoenix commits, booting both eras locally under Podman, and importing Karol's real 2008–2017 blog database.

## What?

Elefanto—titled _Travels Small and Big_ in English and 《大象日記》 ("Elephant Diary") in Traditional Chinese—was Karol's personal blog at `elefanto.vot.pl`.

The GitHub repository dates all the way back to January 2011, when Karol built the original high-school incarnation of Elefanto in Ruby on Rails. In July 2015 he force-pushed a clean-slate Rails 4 rewrite (`ElefantoNew`) over that repository—importing eight years of posts from his earlier blogs—and maintained it across 274 commits through September 2017. He built this rewrite in Poland while completing his B.A. in Chinese Studies at Adam Mickiewicz University in Poznań (fresh off a nine-month exchange in Chengdu, Sichuan), upgraded it to Rails 5.0 in July 2016, kept writing posts on it during his software development internship at Goodlife.TW in Taipei (December 2016 – February 2017), and made the final commits right as he moved to Hamburg to start his first full-time engineering job at Reverse-Retail GmbH. (In May 2018 the archive was migrated again into PostgreSQL for a Phoenix rewrite, which is where the database dump used for these screenshots comes from.)

As the Chinese homepage cheerfully explains, the elephant theme came from a Polish pun: _trąba_ means both an elephant's trunk and a trumpet (which Karol used to play), and unlike cats, dogs, or pigs, virtually nobody on earth dislikes elephants.

## Why?

Since May 2008, Karol had accumulated nearly two hundred diary entries, travel dispatches, and language-learning essays written in a mix of Polish, English, Chinese, and the occasional Russian piece—spread across older hosts whose free-tier databases kept locking him out.

Rather than install WordPress, he used his own archive as a live classroom to teach himself Ruby on Rails, automated testing with RSpec, MySQL, S3 uploads, and Linux deployment. The repository's `README.md` still preserves a refreshingly candid timestamp of that learning curve: _"an early project, made in Rails 4 with a MySQL database, back in the times when I still didn't know about private-public key SSH authentication and Capistrano."_ Even better, the archived English bio states his 2016 career plan outright: to become one of the very few Ruby on Rails developers fluent in Polish, English, and Mandarin Chinese.

## How?

### Bilingual interface for a multilingual archive

Elefanto's interface switches between English and Traditional Chinese (`config/locales/en.yml` and `zh.yml`) via `?lang=`, session persistence, and `Accept-Language` header detection, while the underlying posts span four languages: 104 in Polish, 82 in English, 10 in Chinese, and 1 in Russian.

In the archive index, each entry carries a single-character Chinese language badge—`波` (Polish), `英` (English), `中` (Chinese), or `外` (foreign/other)—alongside language filter buttons. Word counts adapt to the script: alphabetic posts split on whitespace, whereas Chinese posts count Han characters directly via `no_tags.scan(/\p{Han}/).length` and report `"1807 characters"` instead of `"1807 words"`.

### Fractional post numbering, cross-language twins, and Pinyin slugs

Because the blog imported eight years of numbered diary entries, Karol gave `posts.number` a floating-point column so retrospective insertions could slot between existing posts (displayed with a Polish decimal comma like `188,5` and routed as `188-5-...`).

Whenever Karol wrote the same essay in two languages, giving both rows the same `number` automatically linked them via `Post#lang_versions`, rendering a banner at the top of the article pointing readers to the sibling translation. Meanwhile, `stringex`'s `.to_url` automatically transliterated Traditional Chinese titles into clean Pinyin slugs—so 《交通工具與因果報應》 lives at `/blog/190-jiao-tong-gong-ju-yu-yin-guo-bao-ying`.

<figure class="wide-figure">

![English version of post 190, On the Law of Cause and Effect in Public Transportation, showing the automatic link to the Chinese version, category badge, and essay text.](./screen-post-en.png)

<figcaption>Real post #190 in English, automatically cross-linked to its Chinese twin because both records share post number 190.</figcaption>
</figure>

<figure class="wide-figure">

![Traditional Chinese version of post 190 under the 大象日記 header, showing the automatic link back to the English version and Han typography.](./screen-post-zh.png)

<figcaption>The same post #190 viewed under the Traditional Chinese locale (《大象日記》), routed via an auto-generated Pinyin URL slug.</figcaption>
</figure>

### Custom Textile shortcodes, hand-rolled auth, and threaded visit analytics

Posts support both `RedCloth` (Textile) and a fallback mini-wiki parser (`'''bold'''`, `''italic''`) for legacy entries, wrapped in a helper that resolves custom shortcodes: `[[123]]` and `[[123t]]` link directly to another post by number (optionally injecting its title), while `[[Image:...]]` expands to a `Paperclip`-uploaded asset on Amazon S3.

Instead of pulling in Devise or Google Analytics, Karol wrote salted `bcrypt` authentication (`User.authenticate`), protected reader comments with `invisible_captcha`, and logged page views inside a background `Thread.new` borrowing a connection from `ApplicationRecord.connection_pool` to run `geocoder` IP lookups and `browser` user-agent parsing (skipping bots) without blocking the response. The repository also carries 25 RSpec model, controller, helper, and feature test files—an unusually disciplined habit for a self-taught student Rails app.

<figure class="wide-figure">

![Elefanto admin Visits table showing paginated post IDs, timestamps, IP addresses, geocoded cities and countries, and parsed browser strings. Demo visit data.](./screen-admin-visits.png)

<figcaption>Signed-in visit log backed by Elefanto's background VisitLogger thread, geocoder, and browser detection. Demo visit entries shown; blog posts are real.</figcaption>
</figure>

### The 2018 Phoenix & React sequel (`elefanto_phx` / `2137.io`)

Between May and November 2018—starting during his final months at Reverse-Retail GmbH in Hamburg and continuing as he moved to Taipei for his M.A. at National Taiwan Normal University and began working at Access AP Taiwan—Karol rewrote Elefanto a second time across 219 commits in Elixir and Phoenix 1.3 (`elefanto_phx`), moving it to PostgreSQL and relaunching it under a neon Hong Kong night-skyline theme at `2137.io`.

The Phoenix sequel upgraded nearly every layer while keeping all 197 legacy posts intact:
- **Multi-engine rendering & caching:** Each post carries a `rendering_engine` (`markdown` via `Earmark`, `textile` via `Pandex`/Pandoc, or `legacy`), served through a `ConCache` ETS cache with asynchronous `Task.start` view-count updates and a `Redirector` plug preserving old Rails `/posts/...` links.
- **React 16 + Material-UI + Draft.js editor & comments:** Authenticated editing moved to a distraction-free single-page Draft.js editor talking to a `JaSerializer` JSON:API guarded by `Argon2` and `Phoenix.Token`, while reader comments rendered in a dedicated React widget with `PhoenixHtmlSanitizer` and PostgreSQL `inet` IP logging.
- **Responsive uploads & syntax highlighting:** `Arc` + `ExAws` generated 480px, 720px, and 960px ImageMagick renditions for S3, and `Prism.js` added code highlighting for technical posts.

<figure class="wide-figure">

![2137.io Phoenix blog archive showing a three-column Material card grid of Polish, English, and Chinese posts floating over a night Hong Kong skyline header.](./screen-phx-archive.png)

<figcaption>The 2018 Phoenix rewrite (2137.io): three-column Materialize card archive serving the same migrated 197-post PostgreSQL database.</figcaption>
</figure>

<figure class="wide-figure">

![Elefanto Phoenix React 16, Material-UI 3, and Draft.js post editor showing post 190 with its indigo app bar, language selector, and rendering-engine toggle.](./screen-phx-editor.png)

<figcaption>Distraction-free React, Material-UI 3, and Draft.js editor backed by a token-authenticated JSON:API endpoint in Phoenix.</figcaption>
</figure>

The screenshots on this page come from booting both untouched repositories locally under Podman (Ruby 2.5 / Rails 5.0.7 on MariaDB for `elefanto`; Elixir 1.9 / Phoenix 1.3 / Pandoc / Node 10 on PostgreSQL for `elefanto_phx`) and seeding both with all 197 real posts exported from Karol's original database dump, paired with invented categories, sample comments, and visit logs.
