const $ = id => document.getElementById(id);
const number = id => String(id).padStart(2, "0");
let gallery = [], matches = [], expanded = false, imageMode = false;
let requestId = 0;
let selected = null;

function displayCards() {
  $("cards").replaceChildren();
  const visible = expanded ? matches : matches.slice(0, 3);
  visible.forEach(({id, score}, index) => {
    const card = $("card").content.cloneNode(true);
    const caption = gallery[id - 1].caption;
    card.querySelector("img").src = "/photos/" + id;
    card.querySelector("img").alt = caption;
    card.querySelector("strong").textContent = index ? "第 " + (index + 1) + " 名" : "最佳匹配";
    card.querySelector("span").textContent = "图 " + number(id);
    card.querySelector("b").textContent = score.toFixed(3);
    card.querySelector("p").textContent = caption;
    $("cards").append(card);
  });
  $("expand").hidden = matches.length <= 3;
  $("expand").textContent = expanded ? "收起 ↑" : "查看全部 " + matches.length + " 条 ↓";
}

function message(text) {
  $("results").hidden = true;
  $("status").textContent = text;
}

async function search(file = null) {
  // 快速换模式或重复搜索时，只展示最后一次请求的结果。
  const current = ++requestId;
  message("正在计算匹配得分…");
  let url = "/api/text?q=" + encodeURIComponent($("query").value.trim());
  const options = {};
  if (file) {
    if (file.size > 10 * 1024 * 1024) return message("请上传不超过 10 MB 的图片");
    url = "/api/image";
    options.method = "POST";
    options.body = new FormData();
    options.body.append("file", file);
  }
  try {
    const response = await fetch(url, options);
    const data = await response.json();
    if (current !== requestId) return;
    if (!response.ok) return message(data.detail);
    matches = data.matches;
    expanded = false;
    $("title").textContent = imageMode ? "匹配说明" : "匹配图片";
    displayCards();
    $("chart").src = "data:image/png;base64," + data.chart;
    $("chart").style.minWidth = Math.max(600, gallery.length * 58) + "px";
    $("chart").alt = matches.map(m => "图 " + number(m.id) + " 得分 " + m.score.toFixed(3)).join("，");
    $("status").textContent = "";
    $("results").hidden = false;
  } catch {
    if (current === requestId) message("检索失败，请确认本机服务正在运行后重试。");
  }
}

function mode(useImage) {
  imageMode = useImage;
  $("byText").setAttribute("aria-pressed", !useImage);
  $("byImage").setAttribute("aria-pressed", useImage);
  $("textForm").hidden = useImage;
  $("imageForm").hidden = !useImage;
  ++requestId;
  message("");
}

function chooseImage(file) {
  if (!file) return;
  mode(true);
  selected = file;
  URL.revokeObjectURL($("preview").src);
  $("preview").src = URL.createObjectURL(file);
  $("preview").hidden = false;
  $("filename").textContent = file.name;
  search(file);
}

$("textForm").onsubmit = event => { event.preventDefault(); search(); };
document.querySelectorAll("#textForm .examples button").forEach(button => {
  button.onclick = () => { $("query").value = button.textContent; search(); };
});
$("byText").onclick = () => { mode(false); search(); };
$("byImage").onclick = () => { mode(true); if (selected) search(selected); };
$("expand").onclick = () => { expanded = !expanded; displayCards(); };
$("drop").onclick = () => $("upload").click();
$("drop").ondragover = event => { event.preventDefault(); $("drop").classList.add("over"); };
$("drop").ondragleave = () => $("drop").classList.remove("over");
$("drop").ondrop = event => {
  event.preventDefault();
  $("drop").classList.remove("over");
  chooseImage(event.dataTransfer.files[0]);
};
$("upload").onchange = event => {
  chooseImage(event.target.files[0]);
  event.target.value = "";
};
$("library").onclick = $("choose").onclick = () => $("dialog").showModal();
$("close").onclick = () => $("dialog").close();

async function init() {
  try {
    gallery = await (await fetch("/api/gallery")).json();
    $("count").textContent = gallery.length;
    for (const {id, caption} of gallery) {
      const button = document.createElement("button");
      const photo = new Image();
      photo.src = "/photos/" + id;
      photo.alt = caption;
      const label = document.createElement("span");
      label.textContent = "图 " + number(id);
      button.append(photo, label);
      button.onclick = async () => {
        $("dialog").close();
        try {
          const blob = await (await fetch(photo.src)).blob();
          chooseImage(new File([blob], label.textContent, {type: blob.type}));
        } catch {
          message("读取图库图片失败，请重试。");
        }
      };
      $("photos").append(button);
    }
    $("library").disabled = false;
    if (!requestId) search();
  } catch {
    message("无法读取图文库，请刷新页面重试。");
  }
}
init();
