// SRK Sir सिविल सेवा पोर्टल — सारी सेटिंग इसी एक फ़ाइल में
// ⚠ यह फ़ाइल वेबसाइट के साथ सार्वजनिक होती है। इसलिए Gemini key को Google Cloud में
//   "Websites: https://srksirgeography.github.io/*" और "Generative Language API" तक सीमित ज़रूर रखें।
const PORTAL_CONFIG = {
  GEMINI_API_KEY: "AQ.Ab8RN6JWjrdujhiNlHqfgLIWKtJD5AO3qLSF9RV_jAC4BXinTA",
  FIREBASE_CONFIG: {
    apiKey: "AIzaSyDPq4353eixSGeyIU594j-tCEOXkcRhWcU",
    authDomain: "srk-portal.firebaseapp.com",
    databaseURL: "https://srk-portal-default-rtdb.firebaseio.com",
    projectId: "srk-portal",
    storageBucket: "srk-portal.firebasestorage.app",
    messagingSenderId: "208367791019",
    appId: "1:208367791019:web:74b14d56ef7839a7a880ee"
  },
  ADMIN_UID: "iXubVM0gOOeF9ceKs66mitbLTCs2",            // SRK Sir का खाता बनने के बाद "मेरी प्रगति" पेज वाली ID यहाँ
  RECAPTCHA_KEY: "",        // App Check (वैकल्पिक)
  GEMINI_MODEL: "gemini-2.5-flash",
  COPY_MODEL: "gemini-2.5-pro",
  COPY_PER_DAY: 1,          // प्रति विद्यार्थी प्रतिदिन कॉपी जाँच
  AUTO_ADD: true,           // नए प्रश्न तुरंत सबके बैंक में
  MAX_GEN: 100
};
