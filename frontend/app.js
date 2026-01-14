function showRegister(isReg) {
  document.getElementById("auth-title").innerText = isReg
    ? "新規登録"
    : "ログイン";
  document.getElementById("login-buttons").style.display = isReg
    ? "none"
    : "block";
  document.getElementById("register-buttons").style.display = isReg
    ? "block"
    : "none";
}

async function doRegister() {
  const email = document.getElementById("email").value;
  const pw = document.getElementById("password").value;
  if (!email || !pw) return alert("入力してください");

  const res = await fetch("/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email, password: pw }),
  });

  if (res.ok) {
    doLogin(); // そのままログイン関数を実行
  } else {
    const err = await res.json();
    alert("登録エラー: " + (err.detail || "失敗しました"));
  }
}

async function doLogin() {
  const email = document.getElementById("email").value;
  const pw = document.getElementById("password").value;

  const res = await fetch("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email, password: pw }),
  });

  const data = await res.json();
  if (res.ok) {
    document.getElementById("auth-section").style.display = "none";
    document.getElementById("news-section").style.display = "block";
    document.getElementById("welcome-msg").innerText = email + " さん";
    loadLatestNews();
  } else {
    alert(data.detail || "ログイン失敗");
  }
}

async function loadLatestNews() {
  const res = await fetch("/news");
  const data = await res.json();
  renderNews(data.articles);
}

async function searchNews() {
  const keyword = document.getElementById("keyword").value.trim();
  if (!keyword) return;
  const res = await fetch(`/news?q=${encodeURIComponent(keyword)}`);
  const data = await res.json();
  renderNews(data.articles);
}

function renderNews(articles) {
  const list = document.getElementById("news-list");
  list.innerHTML = "";
  if (!articles || articles.length === 0) {
    list.innerHTML = "<p>ニュースがありません</p>";
    return;
  }
  articles.forEach((article) => {
    const card = document.createElement("div");
    card.className = "news-card";
    // renderNews関数内
    card.innerHTML = `
      <img src="${
        article.urlToImage || "https://via.placeholder.com/150"
      }" alt="news image">
      <div class="content">
        <h3>${article.title}</h3>
        <p>${article.description || ""}</p>
        <a href="${article.url}">続きを読む</a> 
      </div>
    `;
    list.appendChild(card);
  });
}
// app.js の最後の方に追加
async function resetSearch() {
  // 検索窓の文字を空にする
  document.getElementById("keyword").value = "";
  // 最新ニュース（トップページの状態）を読み直す
  await loadLatestNews();
}
