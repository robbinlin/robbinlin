# 用 Claude Opus 5.5 做影片：繁體中文導讀

> 本文整理自 [Li-Evan/awesome-opus-5.5-video-prompts](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts)（334 條提示詞、302 位創作者），依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 改寫為繁體中文並加上教學情境的範本。
> 原列表聲明：**提示詞、影片與封面版權屬原作者**；整理、說明、譯文與導演工具箱以 CC BY 4.0 釋出。本文引用的提示詞皆附原作者與原帖連結。
> 資料以原 repo 2026-09-27 的版本為準。

---

## 一、核心觀念：Opus 不「生成」影片，而是「寫程式畫」影片

Opus 5.5 本身不輸出影片。它寫程式碼畫出每一格畫面（HTML Canvas、SVG、Three.js、Remotion、HyperFrames、Manim），
在無頭瀏覽器裡逐格渲染，再用 ffmpeg 合成 MP4。

這帶來三個特性：

| 特性 | 意義 |
|---|---|
| **確定性** | 同樣的程式碼，每次渲染結果都一樣；不像影片生成模型每次「抽卡」。 |
| **可精確修改** | 想改哪裡，就是改一行程式碼再重新渲染。 |
| **擅長的題材** | 動態圖像、教學講解、數學／資料視覺化、產品發表片。**不擅長**：真人、寫實質感與光影（那是影片生成模型的主場）。 |

---

## 二、三分鐘上手

1. 開啟 Claude Code（或 Claude App），模型選 Opus 5.5，effort 調到 **high 或 max**。
2. 安裝一個渲染器，讓它能直接輸出 MP4（本機需要 Node 22+、Chrome、ffmpeg）：
   ```bash
   npx skills add heygen-com/hyperframes   # HyperFrames：HTML/CSS/GSAP 寫場景
   # 或
   npx skills add remotion-dev/skills      # Remotion：用 React 寫影片（公司商用需購買授權）
   ```
   想要 3Blue1Brown 風格的數學講解，就在提示詞中點名用 **Manim**（建議 Manim Community 版）。
3. 開一個空資料夾，貼上提示詞，把主題、品牌、素材換成自己的。
4. 正式渲染前，**先讓它每個場景出一張靜態畫面**；確認後再像導演一樣下修改指令（見第五節）。

---

## 三、六步導演法

整理自 @rexan_wong 拆解數十支「一句 prompt」影片的方法帖（[原帖](https://x.com/rexan_wong/status/2103707054108299437)）。

1. **挑參考片**：指定一兩支節奏、字體你喜歡的影片，叫 Opus 照著做。「點名風格」比「描述風格」有效得多；沒有參考時，它會退回「漸層背景＋置中文字＋全部淡入」的預設套路。
2. **裝渲染器**：用 HyperFrames 或 Remotion，每個場景都是程式碼，改一處只動一行。
3. **用真實素材**：給它真正的截圖、Logo、介面元件，不要讓它自己編按鈕和卡片——現編的 UI 是影片看起來廉價的主因。
4. **一次給足脈絡，要三版分鏡**：品牌、配色、字體、截圖、參考片、你腦中畫面的隨手筆記。三版分鏡讓你「選方向」，而不是在第一版上修修補補。
5. **先審靜態畫面，再做動態**：改分鏡只要幾秒，改成片就得重新渲染。
6. **像導演一樣給意見**：第一版通常已完成大半。說「再好一點」只會得到隨機變動；說鏡頭術語才能得到精準修改。

---

## 四、專業提示詞的結構

取自原列表收藏數最高（1.9 萬+）的 @twoclipping 公開範本（[原帖](https://x.com/twoclipping/status/2103273003555402193)）。

| 區塊 | 放什麼 |
|---|---|
| `<inputs>` | 開工前要 Opus 先向你索取的東西，例如品牌名稱、8–12 張照片或介面截圖、一首約 120 BPM 的免版稅音樂。 |
| `<direction>` | 一段話描述整體風格，**外加禁用清單**（交叉淡化、光暈、粒子、停留超過 1 秒、任何像模板的東西）。禁用清單比風格形容詞更有效。 |
| `<structure>` | 節拍格與場景鏈，例如「120 BPM、54 拍，每一拍都有事發生」，每個場景從上一個場景長出來。 |
| `<build>` | 讓它能被渲染的工程規則：單一 HTML 檔、所有數值都由時間 `seek(t)` 計算、閉式彈簧函數、節拍分析、子格動態模糊。 |
| `<gotchas>` | 已知的失敗模式：鏡頭縮放時文字變糊、文字切換重疊、循環最後一格卡頓。 |
| `<start>` | 第一步做什麼，通常是「先向我要素材，給我看計畫，再寫程式」。 |

---

## 五、導演詞彙表

別說「再好一點」，改說這些。每個詞都對應到 Opus 能在程式碼裡做的具體修改。

| 術語 | 想要的效果 | 可以這樣說 |
|---|---|---|
| push in（推近） | 強調某個元素 | 用 0.8 秒推近到這個按鈕。 |
| pull out（拉遠） | 揭示全貌 | 先貼近圖表，再拉遠到整頁。 |
| hard cut on the beat（卡點硬切） | 換場對準音樂 | 在這裡硬切，落在第 17 拍。 |
| match cut / morph（匹配剪接／變形） | 場景彼此流動 | 這一鏡的圓形變成下一鏡的 Logo。 |
| one continuous take（一鏡到底） | 消除投影片感 | 不要切換，每個場景都從上一個長出來。 |
| hold（停留） | 給觀眾時間閱讀 | 這行字停 1.5 秒再動。 |
| slow to 0.7x（放慢） | 讓太急的節奏冷靜下來 | 所有縮放都放慢到 0.7 倍。 |
| stagger（錯開） | 避免元素同時蹦出 | 卡片間隔 80 毫秒依序進場。 |
| ease-out / spring（緩出／彈簧） | 動作不那麼機械 | 用帶一點點過衝的彈簧，不要彈跳式緩動。 |
| parallax（視差） | 平面畫面增加深度 | 前景移動比背景快。 |
| rack focus（移焦／景深） | 讓焦點一目了然 | 背景模糊，只有產品清晰。 |
| mask reveal（遮罩揭示） | 有質感的文字進場 | 文字從遮罩線下升起，而不是淡入。 |
| kinetic typography（動態文字） | 讓文字帶節奏 | 旁白逐字出現，對齊音波。 |
| whip pan（甩鏡） | 有力的轉場 | 帶動態模糊甩向左邊進下一場。 |
| speed ramp（變速） | 讓關鍵時刻有重量 | 在 drop 前降到 0.3 倍，再彈回原速。 |
| screen-studio zoom（游標跟隨縮放） | 產品操作示範 | 游標點哪裡就放大哪裡，游標一起縮放。 |
| seamless loop（無縫循環） | 可放在網頁上循環 | 最後一格與第一格完全相同，含游標位置與速度。 |
| beat grid（節拍格） | 全片跟音樂同步 | 先分析歌曲節拍，每一拍安排一個變化。 |

---

## 六、「一句話出片」健檢表

拿第一版成片對照下表，再決定要改什麼。七個症狀出自動畫函式庫作者 @DavidKPiano（[原帖](https://x.com/DavidKPiano/status/2103919227853783445)），對策出自原列表。

| 症狀 | 對策 |
|---|---|
| 節奏太快 | 所有動作放慢到 0.7 倍，關鍵文字至少停留 1 秒。 |
| 特效太多 | 在提示詞加禁用清單（光暈、粒子、交叉淡化、漸層）。 |
| 缺乏一致性，畫面往四面八方動 | 每個場景只用一個運動軸向，或要求一鏡到底。 |
| 沒有焦點 | 指定每個場景只講一件事，並推近它。 |
| 到處都是同一種緩動 | 要求帶微過衝的彈簧，並讓不同元素的時間錯開。 |
| 沒有編排 | 給它節拍格，每一拍分配一個變化。 |
| 動作沒有意義 | 說明每個動作要解釋什麼，例如「長條變長，表示營收翻倍」。 |

---

## 七、九大分類一覽

| | 分類 | 數量 | 原列表連結 |
|---|---|---:|---|
| 🎬 | 動效與作品集 | 48 | [showreel](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/showreel.md) |
| 🚀 | 產品發表與廣告 | 136 | [launch](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/launch.md) |
| 🧠 | 科普與講解 | 31 | [explainer](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/explainer.md) |
| 📜 | 歷史與紀錄 | 20 | [history](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/history.md) |
| 🎵 | MV 與歌詞動畫 | 18 | [music](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/music.md) |
| 🎨 | 敘事、手繪與定格 | 36 | [story](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/story.md) |
| 🪞 | 讓 Opus 講自己 | 16 | [self](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/self.md) |
| 🧊 | 3D、著色器與世界 | 15 | [worlds](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/worlds.md) |
| 🔁 | 改編與重製 | 14 | [remix](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts/blob/main/zh-CN/prompts/remix.md) |

線上畫廊（可預覽影片）：<https://li-evan.github.io/awesome-opus-5.5-video-prompts/?lang=zh>

---

## 八、教學類精選提示詞（附原帖）

以下挑出最適合課堂與教材的案例。提示詞為原文照錄（中文原文轉為繁體字），外文附繁中譯文。

### 1. 什麼是 Transformer（約 12 分鐘）
[@dotey](https://x.com/dotey) · Remotion · TTS · 🔖 1.6k
```text
幫我用js製作一個影片，主題是：什麼是 Transformer
要深入淺出，讓高中生也能看得懂，不僅high level說的清楚，也要有細節，包括注意力機制，甚至一些數學概念

你可以用任何工具或者安裝工具，可以聯網檢索

請給我驚喜
```

### 2. 線稿風「大氣環流」地理課（近 5 分鐘）
[@akokoi1](https://x.com/akokoi1/status/2102606609574941028) · TTS · SVG · 作者稱約 26 分鐘完成
```text
做一個動畫，講解高中地理知識點「大氣環流」。風格輕鬆有趣，動畫格式為線稿，添加合適的音樂，請務必做到引人入勝，字幕用中英雙語，解說用TTS，如果 TTS 介面有關閉浮水印的參數就關掉，文件在TTS.md，API KEY 和音色分別是 .env 裡的 APIKEY 和 VOICE，最終影片要能直接匯出。
```

### 3. Manim 導數概念教學（7 分半）
[@LinearUncle](https://x.com/LinearUncle/status/2103128559174971663) · Manim · edge-tts
```text
請用Manim給我製作一個導數概念學習的影片，要求通俗易懂，並且有例子，引人思考。配音使用edge-tts
```

### 4. 九種畫風講遞迴（75 秒）
[@emollick](https://x.com/emollick/status/2103688362960019567) · SVG · Python
```text
A video explaining recursion, where every explanation about recursion has a radically different video style, make this self-referential & clever & fast moving.
```
> 譯：一段解釋遞迴的影片，每一段關於遞迴的解釋都採用截然不同的影片風格，讓它自我指涉、機智、節奏飛快。

### 5. 加密如何保護檔案傳輸（96 秒）
[@SyntaxDiffusion](https://x.com/SyntaxDiffusion/status/2103182358635532377) · Python · ffmpeg
```text
create an insightful, yet state of the art visualization for how encryption works with secure file transfers
```
> 譯：做一個既有洞見、又達到當前最高水準的視覺化，講清楚加密在安全檔案傳輸中如何運作。

### 6. LLM 上下文視窗如何累積（約 100 秒，兩段提示詞）
[@joaoli13](https://x.com/joaoli13/status/2102805376466891137)（原文為葡萄牙文，以下為譯文）
```text
做一個 JavaScript 動畫，展示 LLM 如何在上下文視窗中逐步組合使用者的提問和生成的回答。重要的是區分輸入上下文視窗和輸出上下文視窗，兩者通常大小不同；還要展示在輸出上下文視窗中生成的回答會被轉移並串接到輸入視窗的上下文中。要清晰、有教學性。

PROMPT2：
把動畫產生為 MP4 格式供下載
```

### 7. 30 秒講黎曼猜想
[@hyuki](https://x.com/hyuki/status/2102899830951731601)（原文日文）
> 譯：用 JavaScript 做一個 30 秒左右的黎曼猜想講解影片（不要有任何數學錯誤）。

### 8. 手繪白板講解（兩段式）
[@tak3sh8](https://x.com/tak3sh8/status/2103667481139441895)
```text
Prompt 1: "Do a quick hand-drawn whiteboard animations explaining what is replica symmetry breaking in the SK model"
Prompt 2: "build the mp4 version with narration"
```
> 心得：先做「動畫」確認內容，第二句再要求「加旁白輸出 MP4」，是很省力的兩段式流程。

---

## 九、給教學者的提示詞範本（本文自擬）

以下範本依前述結構改寫，可直接替換 `【】` 內容使用。

### 範本 A：統計／心理測驗概念講解（Manim）
```text
請用 Manim Community 製作一支約 3 分鐘的教學影片，主題：【標準差與常態分配】。
對象：【大學一年級、沒有數學背景的學生】。

<direction>
- 3Blue1Brown 風格：深色背景、單一強調色、公式逐項出現。
- 禁用：粒子、光暈、交叉淡化、置中文字疊在漸層上。
- 每個畫面只講一件事，關鍵公式至少停留 1.5 秒。
- 所有文字用繁體中文，字型用 Noto Sans TC。
</direction>

<structure>
1. 用一個生活例子開場（例如：班上身高）。
2. 把資料點畫成點圖，再長成直方圖。
3. 直方圖平滑成常態曲線，標出 ±1、±2 個標準差的面積。
4. 一題思考題收尾。
</structure>

<start>
先給我三版分鏡（每版 5–7 個場景、每場景一句說明），我選定後，每個場景先出一張靜態畫面給我確認，再渲染 MP4。
配音使用 edge-tts，聲音 zh-TW-HsiaoChenNeural，並產生繁中字幕 .srt。
</start>
```

### 範本 B：用真實資料做視覺化短片
```text
這個資料夾裡有 【bfi.csv】（【Big Five 人格量表題項資料】）。
請先讀取資料並告訴我欄位與摘要統計，然後提出 3 個值得用動畫呈現的發現。
我選定一個後，用 HyperFrames 做一支 60 秒的資料敘事短片：
- 每個動作都要「解釋」一件事（例如：長條變長代表平均分數較高）。
- 數字必須與實際計算結果一致，渲染前把用到的數字列給我核對。
- 一鏡到底，不要投影片式切換；結尾停在一張可截圖的總結畫面。
```

### 範本 C：歷史／時間軸
```text
做一支 2 分鐘的動畫，講【臺灣高等教育的發展史】，以時間軸一鏡到底推進。
每個年代用一個視覺隱喻（不要只是文字卡），年份數字用 kinetic typography。
先上網查證史實並列出你引用的來源與年份，讓我確認無誤後再開始寫程式。
繁體中文字幕，配一段平靜的鋼琴配樂（用程式合成或免版稅來源）。
```

### 常用追加指令
- 「先每個場景出一張靜態畫面，不要渲染影片。」
- 「把所有動作放慢到 0.7 倍，關鍵文字停留 1.5 秒。」
- 「在場景 3 推近到公式，0.8 秒，用帶微過衝的彈簧。」
- 「檢查所有數學與數字，列出可能錯誤的地方。」
- 「輸出 1920×1080、30fps 的 MP4，並附 .srt 字幕檔。」

---

## 十、工具與延伸資源

**渲染器與框架**
- [HyperFrames](https://github.com/heygen-com/hyperframes)：HeyGen 開源、專為 Agent 設計的 HTML 轉影片渲染器。
- [Remotion](https://github.com/remotion-dev/remotion) ＋ [官方 Agent Skills](https://github.com/remotion-dev/skills)：用 React 寫影片（商用需授權）。
- [Manim Community](https://github.com/ManimCommunity/manim)：數學動畫引擎，文件完整，適合教學。
- [three.js](https://github.com/mrdoob/three.js)、[p5.js](https://github.com/processing/p5.js)：3D 與生成藝術。

**做影片的 Agent Skill**
- [onetake](https://github.com/feitangyuan/onetake)：一鏡到底、不像投影片的動效短片。
- [guizang-product-video-skill](https://github.com/op7418/guizang-product-video-skill)：產品宣傳片，含分鏡、配樂與音效。
- [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)：附 39 種影片風格的作品庫與導演筆記。

**素材**
- [Mixkit](https://mixkit.co/free-stock-music/)：免費音樂；[Pexels Videos](https://www.pexels.com/videos/)：免費影片素材；[21st.dev](https://21st.dev)：真實的 React/Tailwind 介面元件。

**教學與分析**
- [Opus 5.5 is good at explainer videos（Hacker News 討論）](https://news.ycombinator.com/item?id=49836374)
- [每一格都用 JavaScript 畫的動畫是怎麼做的](https://www.iart.ai/blog/ai-javascript-animation)：`draw(t)` 純函式、固定隨機種子、Web Audio 配樂。

---

## 授權與出處

- 原始整理：Li-Evan，[awesome-opus-5.5-video-prompts](https://github.com/Li-Evan/awesome-opus-5.5-video-prompts)，CC BY 4.0。
- 本文：繁體中文改寫、第九節範本為新增內容，同樣以 CC BY 4.0 釋出。
- 第八節所引提示詞版權屬各原作者，僅供參考學習，請點原帖連結查看完整脈絡。
