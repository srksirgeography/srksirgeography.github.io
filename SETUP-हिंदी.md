# SRK Sir सिविल सेवा पोर्टल — फ़ाइनल सेटअप गाइड

एक बार सेटअप (लगभग 45 मिनट, बेहतर हो लैपटॉप पर)। उसके बाद पोर्टल अपने-आप चलता रहेगा।

## पोर्टल की फ़ाइलें (zip के अंदर)
| फ़ाइल | काम |
|---|---|
| `index.html` | पूरा पोर्टल |
| `photo.jpg`, `logo.jpg` | SRK Sir की फोटो व लोगो (हर पेज पर) |
| `ca.json` | Telegram से आई करेंट अफेयर्स पोस्ट (अपने-आप भरती है) |
| `pyq.json` | पिछले वर्षों के आधिकारिक प्रश्न (प्रश्नपत्र PDF से अक्षरशः जोड़े जाते हैं) |
| `manifest.json`, `sw.js` | फ़ोन में "ऐप की तरह इंस्टॉल" और ऑफ़लाइन खुलना |
| `scripts/telegram_sync.py` | Telegram चैनल पढ़ने वाली स्क्रिप्ट |
| `.github/workflows/telegram.yml` | उस स्क्रिप्ट को हर घंटे चलाने का आदेश |

---

## भाग 1 — Firebase (लॉगिन + डेटाबेस, मुफ़्त)
1. https://console.firebase.google.com → अपने Gmail से लॉगिन → **Add project** → नाम `srk-portal` → Analytics बंद → Create।
2. **Build → Authentication → Get started → Email/Password → Enable → Save**।
3. **Build → Firestore Database → Create database** → लोकेशन `asia-south1 (Mumbai)` → *Production mode*।
4. **Build → Realtime Database → Create database** → *Locked mode*।
5. ⚙️ **Project settings → General → Your apps → `</>` (Web)** → नाम `portal` → Register → `firebaseConfig` दिखेगा।
6. `index.html` में सबसे ऊपर `window.FB_CONFIG=...` में ये 5 मान भरें: apiKey, authDomain, databaseURL (Realtime Database पेज के ऊपर का पता), projectId, appId।

## भाग 2 — मुफ़्त होस्टिंग (GitHub Pages)
1. https://github.com पर खाता बनाएँ (जैसे `srksirgeography`)।
2. **New repository** → नाम `srksirgeography.github.io` → **Public** → Create।
3. **Add file → Upload files** → zip खोलकर सारी फ़ाइलें व फ़ोल्डर (`scripts`, `.github`) खींचकर डालें → Commit।
   (फ़ोन से `.github` फ़ोल्डर अपलोड न हो तो: **Add file → Create new file** → नाम में `.github/workflows/telegram.yml` लिखें → zip वाली फ़ाइल का पूरा पाठ चिपकाएँ → Commit। `scripts/telegram_sync.py` भी ऐसे ही।)
4. 2–5 मिनट बाद पोर्टल: `https://srksirgeography.github.io`
5. Firebase में: **Authentication → Settings → Authorized domains → Add domain** → `srksirgeography.github.io`।

## भाग 3 — पूरा नियंत्रण केवल SRK Sir को (सबसे ज़रूरी)
1. पोर्टल खोलें → **नया खाता बनाएँ** (अपने नाम, मोबाइल, ईमेल से)।
2. **मेरी प्रगति** पेज पर "आपकी खाता ID" दिखेगी → **कॉपी** करें।
3. `index.html` में `window.ADMIN_UID=""` के अंदर यह ID चिपकाएँ।
4. नीचे दिए **Firestore नियमों** में `ADMIN_UID_YAHAN` की जगह भी यही ID लिखें → Firestore → **Rules** → Publish।
5. Realtime Database → **Rules** → नीचे वाले नियम → Publish।
6. नई `index.html` GitHub पर फिर से अपलोड करें।

अब केवल आपका खाता ही: एडमिन पेज, सभी मोबाइल नंबर, प्रश्न स्वीकृत/हटाना, सूचना डालना, "सर की पसंद", आदर्श उत्तर, किसी विद्यार्थी को रोकना, फ़र्ज़ी स्कोर हटाना — कर सकता है। यह नियम Google के सर्वर पर लागू होते हैं, इसलिए पेज का कोड बदलकर भी कोई एडमिन नहीं बन सकता।

### App Check (नकली वेबसाइट/स्क्रिप्ट से हमला रोकना) — अनुशंसित
1. https://www.google.com/recaptcha/admin → **v3** → डोमेन `srksirgeography.github.io` → Submit → **Site key** और **Secret key** मिलेंगी।
2. Firebase → **Build → App Check → Apps → Web app → reCAPTCHA v3** → Secret key डालें → Save।
3. `index.html` में `window.RECAPTCHA_KEY=""` में **Site key** डालें → GitHub पर अपलोड।
4. एक-दो दिन सब ठीक चले तो App Check में Firestore और Realtime Database के लिए **Enforce** दबाएँ।

## भाग 4 — SRK सहायक, नए प्रश्न, कॉपी जाँच (Gemini, मुफ़्त)
1. https://aistudio.google.com → उसी Gmail से → **Get API key → Create API key** (Firebase वाला प्रोजेक्ट चुनें)।
2. key को `index.html` में `window.GEMINI_KEY=""` में चिपकाएँ।
3. **सुरक्षा:** https://console.cloud.google.com → APIs & Services → Credentials → उस key पर क्लिक →
   *Application restrictions* = **Websites** → `https://srksirgeography.github.io/*`;
   *API restrictions* = **Generative Language API** → Save। अब दूसरी वेबसाइट यह key इस्तेमाल नहीं कर पाएगी।
4. पोर्टल में कहीं "AI" शब्द नहीं दिखता — सहायक "SRK Sir सहायक" नाम से उत्तर देता है; जाँच "स्वचालित जाँच" कहलाती है।
5. Google नया मॉडल लाए तो `window.GEMINI_MODEL` में नाम बदल दें।

## भाग 5 — Telegram करेंट अफेयर्स अपने-आप
1. GitHub रिपॉज़िटरी → **Actions** टैब → workflows चालू करने को कहे तो **Enable** दबाएँ।
2. **Telegram करेंट अफेयर्स अपडेट → Run workflow** दबाकर पहली बार चलाएँ।
3. इसके बाद हर घंटे चैनल `t.me/Srksirgeography` की नई पोस्ट, PDF के नाम और फोटो पोर्टल के "करेंट अफेयर्स" पेज पर आ जाएँगी। आपको सिर्फ़ Telegram पर पोस्ट करना है।
4. चैनल **Public** रहना चाहिए। PDF खोलने का बटन विद्यार्थी को Telegram पोस्ट पर ले जाता है (PDF Telegram पर ही रहती हैं)।
5. GitHub कभी 60 दिन की निष्क्रियता पर समय-आधारित कार्य रोक दे तो Actions टैब में एक बार **Enable** दबा दें।

---

## Firestore नियम (`ADMIN_UID_YAHAN` बदलें)
```
rules_version = '2';
service cloud.firestore {
  match /databases/{db}/documents {
    function signed() { return request.auth != null; }
    function admin() { return signed() && request.auth.uid == 'ADMIN_UID_YAHAN'; }
    function ok() { return signed() && !exists(/databases/$(db)/documents/blocked/$(request.auth.uid)); }

    match /users/{uid} {
      allow read: if true;
      allow write: if ok() && request.auth.uid == uid;
    }
    match /private/{uid} {               // मोबाइल नंबर — केवल वही विद्यार्थी और SRK Sir
      allow read: if admin() || (signed() && request.auth.uid == uid);
      allow create, update: if ok() && request.auth.uid == uid
        && request.resource.data.mobile.matches('^[6-9][0-9]{9}$');
      allow delete: if admin();
    }
    match /blocked/{uid} {
      allow read: if admin() || (signed() && request.auth.uid == uid);
      allow write: if admin();
    }
    match /results/{id} {
      allow read: if true;
      allow create: if ok() && request.resource.data.uid == request.auth.uid
        && request.resource.data.total >= 25 && request.resource.data.total <= 200
        && request.resource.data.score <= request.resource.data.total * 3;
      allow delete: if admin();
    }
    match /answers/{id} {
      allow read: if true;
      allow create: if ok() && request.resource.data.uid == request.auth.uid
        && request.resource.data.likes == 0 && request.resource.data.pick == false
        && request.resource.data.text.size() <= 5000;
      allow update: if admin() || (ok()
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['likes','likedBy'])
        && !(request.auth.uid in resource.data.likedBy)
        && request.resource.data.likes == resource.data.likes + 1
        && request.resource.data.likedBy.size() == resource.data.likedBy.size() + 1);
      allow delete: if admin() || (signed() && request.auth.uid == resource.data.uid);
    }
    match /qbank/{id} {                  // प्रश्न बैंक — लॉगिन विद्यार्थी नए प्रश्न जोड़ सकते हैं; हटाना केवल SRK Sir
      allow read: if true;
      allow create: if admin() || (ok() && request.resource.data.o.size() == 4
        && request.resource.data.h.size() <= 600 && request.resource.data.rep == 0
        && request.resource.data.by == request.auth.uid);
      allow delete: if admin();
      allow update: if admin() || (ok()
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['rep'])
        && request.resource.data.rep == resource.data.rep + 1);
    }
    match /qpending/{id} {               // विद्यार्थियों के बनाए प्रश्न — स्वीकृति के बाद ही बैंक में
      allow create: if ok() && request.resource.data.o.size() == 4 && request.resource.data.h.size() <= 600;
      allow read, delete: if admin();
    }
    match /usage/{id} {                  // कॉपी जाँच की गिनती — प्रति विद्यार्थी प्रतिदिन 1 कॉपी
      allow read: if admin() || (signed() && resource.data.uid == request.auth.uid);
      allow create: if ok() && id == request.auth.uid + '_' + request.resource.data.date
        && request.resource.data.uid == request.auth.uid && request.resource.data.n == 1;
      allow update: if ok() && resource.data.uid == request.auth.uid
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['n'])
        && request.resource.data.n == resource.data.n + 1 && request.resource.data.n <= 1;
    }
    match /meta/{d} {
      allow read: if true;
      allow create: if admin() || (ok() && request.resource.data.qbank <= 100);
      allow update: if admin() || (ok()
        && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['qbank'])
        && request.resource.data.qbank > resource.data.qbank
        && request.resource.data.qbank <= resource.data.qbank + 100);
    }
    match /model/{q} {                   // आदर्श उत्तर — पहली बार स्वचालित बनता है, फिर केवल SRK Sir बदल सकते हैं
      allow read: if true;
      allow create: if admin() || (ok() && request.resource.data.by == 'auto' && request.resource.data.text.size() <= 12000);
      allow update, delete: if admin();
    }
    match /suggest/{id} {                // SRK Sir का सुझाव — एक बार बना उत्तर सबके लिए स्थायी
      allow read: if true;
      allow create: if admin() || (ok() && request.resource.data.by == 'auto'
        && request.resource.data.uid == request.auth.uid && request.resource.data.a.size() <= 6000);
      allow update, delete: if admin();
    }
    match /notices/{n} { allow read: if true; allow write: if admin(); }
    match /reviews/{uid} {
      allow read: if true;
      allow write: if ok() && request.auth.uid == uid;
      allow delete: if admin();
    }
  }
}
```

## Realtime Database नियम ("अभी ऑनलाइन" गिनती)
```
{
  "rules": {
    "online": {
      ".read": true,
      "$k": { ".write": true, ".validate": "newData.isBoolean() || !newData.exists()" }
    }
  }
}
```

---

## मुफ़्त सीमाएँ — ईमानदार जानकारी
- **Firebase (Spark):** लॉगिन मुफ़्त; Firestore में प्रतिदिन लगभग 50,000 पढ़ना / 20,000 लिखना मुफ़्त — शुरुआत के हज़ारों विद्यार्थियों के लिए पर्याप्त। "अभी ऑनलाइन" गिनती एक साथ 100 कनेक्शन तक सही रहती है; इससे ज़्यादा पर गिनती रुक सकती है, बाकी पोर्टल चलता रहेगा।
- **Gemini (मुफ़्त):** प्रति मिनट/प्रति दिन अनुरोधों की सीमा (AI Studio में देखें)। सीमा पार होने पर उस दिन सहायक/जाँच रुकेगी, बाकी पोर्टल चलेगा। मुफ़्त प्लान में भेजा गया पाठ Google अपनी सेवाएँ सुधारने में उपयोग कर सकता है — इसलिए मोबाइल नंबर जैसा निजी डेटा कभी नहीं भेजा जाता। कॉपी जाँच प्रति विद्यार्थी प्रतिदिन 1 कॉपी, हर कॉपी अधिकतम 35 पन्ने (50 MB) — गिनती सर्वर पर होती है। जाँच `gemini-2.5-pro` से होती है (उसकी मुफ़्त सीमा खत्म हो तो अपने-आप `gemini-2.5-flash`), और हर जाँच दो बार मिलाई जाती है।
- **GitHub Pages व Actions:** सार्वजनिक रिपॉज़िटरी के लिए मुफ़्त।
- **स्कोर:** विद्यार्थी के फ़ोन में गिना जाता है; नियम असंभव स्कोर रोकते हैं, फिर भी कोई संदिग्ध स्कोर दिखे तो "आज के टॉपर" में "हटाएँ" दबाएँ या विद्यार्थी को एडमिन पेज से रोकें। पूरी तरह सर्वर पर स्कोर गिनने के लिए Firebase Blaze प्लान (उपयोग के हिसाब से भुगतान) लगेगा।
- **पोर्टल के अंदर खुलना:** सभी लिंक पोर्टल के अंदर खुलते हैं, पर कई सरकारी साइटें अपने पेज दूसरी वेबसाइट में खुलने नहीं देतीं — वहाँ "नए टैब में" बटन से खुलेगा।

## कोई भी विद्यार्थी, किसी भी टॉपिक पर नए प्रश्न
- MCQ पेज पर "नए प्रश्न तुरंत बनवाएँ" में कोई भी टॉपिक लिखें, जैसे "भारत की मृदाएँ", और 25 से 100 तक संख्या चुनें।
- या SRK सहायक से लिखें: "73वें संशोधन पर 40 प्रश्न चाहिए"। प्रश्न बनते ही "अभी टेस्ट दें" बटन आ जाता है।
- `index.html` में `window.AUTO_ADD=true` है, इसलिए बने हुए प्रश्न तुरंत सबके बैंक में जुड़ जाते हैं। `false` करने पर ये पहले आपकी स्वीकृति में जाएँगे।
- गलत प्रश्न पर 3 विद्यार्थी रिपोर्ट करें तो वह अपने-आप छिप जाता है। आप एडमिन होकर उसे टेस्ट के दौरान "हटाएँ" से हटा सकते हैं।
- एक विद्यार्थी एक दिन में अधिकतम 300 नए प्रश्न बनवा सकता है, ताकि Gemini की मुफ़्त सीमा सबके लिए बची रहे। यह संख्या `index.html` में बदली जा सकती है।

## SRK Sir का सुझाव व आदर्श उत्तर — स्थायी
- विद्यार्थी कोई सुझाव पूछे तो पहले देखा जाता है कि यही प्रश्न पहले पूछा गया है या नहीं; हाँ तो सबको वही सहेजा हुआ उत्तर।
- नया प्रश्न हो तो एक संतुलित उत्तर बनकर स्थायी रूप से सहेजा जाता है ("जाँच बाकी")। आप एडमिन खाते से "संपादित/स्वीकृत करें" दबाएँ — तब उस पर "SRK Sir द्वारा स्वीकृत" लिखा आएगा।
- उत्तर-लेखन के हर प्रश्न का आदर्श उत्तर भी पहली माँग पर बनकर स्थायी हो जाता है; आप उसे बदलकर स्वीकृत कर सकते हैं।

## हिंदी / English
- सबसे ऊपर "English" बटन दबाते ही पूरा पोर्टल English में चलने लगता है: मेन्यू, बटन, सिलेबस, प्रश्न, सहायक के उत्तर, कॉपी जाँच की टिप्पणियाँ और अंक-पत्र भी। "हिंदी" दबाने पर फिर हिंदी में आ जाता है। बच्चे की चुनी भाषा याद रहती है।
- English में MCQ प्रश्न English में बड़े अक्षरों में और नीचे छोटे अक्षरों में हिंदी में दिखता है। इससे दोनों माध्यम के बच्चों को मदद मिलती है।
- नया बटन या संदेश जोड़ें तो उसका English अनुवाद `index.html` की `const D={` सूची में जोड़ दें।

## नए प्रश्न / सामग्री जोड़ना
- **सबसे आसान:** एडमिन पेज → "प्रश्न बैंक बढ़ाएँ" → विषय चुनें → 25 नए प्रश्न सीधे जुड़ जाते हैं।
- विद्यार्थी जो नए प्रश्न बनाते हैं, वे एडमिन पेज में "स्वीकृति हेतु" आते हैं — **सभी स्वीकारें** या एक-एक करके।
- उत्तर-लेखन प्रश्न: `index.html` में `ANS` सूची में जोड़ें (पहला मान हर प्रश्न का अलग id)।
- सूचना (परीक्षा तिथि, अधिसूचना): होम पेज पर "सूचना जोड़ें" (केवल आपको दिखता है)।
