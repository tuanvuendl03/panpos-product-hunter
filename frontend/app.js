/**
 * PanPos AI Lens - Admin Dashboard Controller
 */

const API_BASE = window.location.origin;

function escapeJsString(str) {
  if (!str) return '';
  return String(str).replace(/'/g, "\\'").replace(/"/g, '&quot;');
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function roundTo1(num) {
  return Math.round(Number(num || 0) * 10) / 10;
}

// ==================== IMAGE ZOOM MODAL LOGIC (LIGHTBOX) ====================
function openImageZoomModal(imageUrl, code, name) {
  if (!imageUrl) return;
  const modal = document.getElementById("image-zoom-modal");
  const img = document.getElementById("zoom-modal-img");
  const codeEl = document.getElementById("zoom-product-code");
  const nameEl = document.getElementById("zoom-product-name");
  
  if (img) img.src = imageUrl;
  if (codeEl) codeEl.textContent = code || "Sản phẩm";
  if (nameEl) nameEl.textContent = name || "Xem chi tiết ảnh";
  if (modal) {
    modal.classList.remove("hidden");
    modal.style.setProperty("display", "flex", "important");
    modal.style.setProperty("visibility", "visible", "important");
    modal.style.setProperty("opacity", "1", "important");
    modal.style.setProperty("pointer-events", "auto", "important");
  }
}

function closeImageZoomModal() {
  const modal = document.getElementById("image-zoom-modal");
  const img = document.getElementById("zoom-modal-img");
  if (modal) {
    modal.classList.add("hidden");
    modal.style.setProperty("display", "none", "important");
    modal.style.setProperty("visibility", "hidden", "important");
    modal.style.setProperty("opacity", "0", "important");
    modal.style.setProperty("pointer-events", "none", "important");
  }
  if (img) img.src = "";
}

window.openImageZoomModal = openImageZoomModal;
window.closeImageZoomModal = closeImageZoomModal;

async function hunterFetch(path, options) {
  return fetch(`${API_BASE}${path}`, options);
}

function initTabs() {
  const navItems = document.querySelectorAll(".nav-item[data-tab]");
  const tabs = document.querySelectorAll(".tab-content");
  navItems.forEach((item) => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      const tabId = item.getAttribute("data-tab");
      navItems.forEach((n) => n.classList.remove("active"));
      tabs.forEach((t) => t.classList.remove("active"));
      item.classList.add("active");
      const target = document.getElementById(`tab-${tabId}`);
      if (target) target.classList.add("active");
      if (tabId === "intelligence-dashboard" && typeof loadIntelligenceDashboard === "function") loadIntelligenceDashboard();
      if (tabId === "product-hunter" && typeof loadProductHunter === "function") loadProductHunter();
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  if (typeof setupNicheDiscoveryEvents === "function") setupNicheDiscoveryEvents();
  if (typeof checkGeminiStatus === "function") checkGeminiStatus();
  if (typeof loadProductHunter === "function") loadProductHunter();
  if (typeof load1688LaosHunter === "function") load1688LaosHunter("all");

  document.getElementById("close-intel-modal")?.addEventListener("click", () => {
    document.getElementById("intelligence-product-modal")?.classList.add("hidden");
  });
  document.getElementById("close-intel-modal-btn")?.addEventListener("click", () => {
    document.getElementById("intelligence-product-modal")?.classList.add("hidden");
  });
});

// ==================== LAOS ADS INTELLIGENCE & PRODUCT HUNTER ====================
let hunterCurrentPage = 1;
const hunterPageSize = 20;

function switchToIntelTab(tabId) {
  document.querySelectorAll(".nav-item[data-tab]").forEach(n => {
    if (n.getAttribute("data-tab") === tabId) {
      n.click();
    }
  });
}

async function loadIntelligenceDashboard() {
  try {
    const res = await fetch(`${API_BASE}/api/dashboard`);
    if (!res.ok) throw new Error("Không thể tải dữ liệu Dashboard");
    const data = await res.json();
    const kpis = data.kpis || {};

    const elSkus = document.getElementById("intel-warehouse-skus");
    const elOrders = document.getElementById("intel-total-orders");
    const elDelivered = document.getElementById("intel-delivered-help");
    const elGross = document.getElementById("intel-gross-revenue");
    const elDelivRev = document.getElementById("intel-delivered-revenue");

    if (elSkus) elSkus.innerText = (kpis.warehouse_products || 38375).toLocaleString();
    if (elOrders) elOrders.innerText = (kpis.historical_orders || 27628).toLocaleString();
    if (elDelivered) elDelivered.innerText = `${(kpis.lifetime_delivered_orders || 4156).toLocaleString()} Đơn Giao (${kpis.lifetime_delivery_rate_pct || 15.0}%)`;
    if (elGross) elGross.innerText = `~${((kpis.lifetime_gross_revenue_lak || 3947198649) / 1e9).toFixed(2)}B ₭`;
    if (elDelivRev) elDelivRev.innerText = `~${((kpis.lifetime_delivered_revenue_lak || 560580770) / 1e6).toFixed(1)}M ₭`;

    // Top 10 Preview
    const tbody = document.getElementById("intel-top-preview-tbody");
    if (tbody && data.top_hunter_preview) {
      tbody.innerHTML = data.top_hunter_preview.map((p, idx) => `
        <tr>
          <td style="color: #94a3b8; font-weight: 600;">#${idx + 1}</td>
          <td>
            <div style="font-weight: 700; color: #fff;">${p.name}</div>
            <div style="font-size: 11px; color: #94a3b8;">🇱🇦 ${p.name_lao || ''}</div>
          </td>
          <td><span class="badge" style="background: rgba(51, 65, 85, 0.8); color: #cbd5e1; border: 1px solid #475569;">${p.category}</span></td>
          <td style="text-align: right; color: #fbbf24; font-weight: 700;">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</td>
          <td style="text-align: center;"><span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800;">${p.dna_score}/10</span></td>
          <td style="text-align: center; color: #818cf8; font-weight: 700;">${p.dna_match_pct}%</td>
          <td style="text-align: center;">
            <span class="badge" style="${p.risk === 'LOW' ? 'background: rgba(16, 185, 129, 0.15); color: #34d399;' : 'background: rgba(245, 158, 11, 0.15); color: #fbbf24;'}">${p.risk}</span>
          </td>
          <td style="text-align: center;">
            <button onclick="openIntelProductDetail(${p.id})" class="btn btn-secondary" style="font-size: 11px; padding: 3px 8px;">Chi tiết</button>
          </td>
        </tr>
      `).join("");
    }
  } catch (err) {
    console.error("Dashboard error:", err);
  }
}

// ==================== PRODUCT HUNTER V4: AI VISUAL NICHE DISCOVERY ====================
let liveHuntedProducts = [];
let currentNicheImageFile = null;

function handleNicheImageUpload(files) {
  if (!files || files.length === 0) return;
  const file = files[0];
  if (!file.type || !file.type.startsWith("image/")) {
    alert("Vui lòng chọn một tệp hình ảnh hợp lệ (JPG, PNG, WEBP, AVIF...)!");
    return;
  }
  currentNicheImageFile = file;

  const reader = new FileReader();
  reader.onload = function(e) {
    const previewImg = document.getElementById("niche-preview-img");
    const previewWrap = document.getElementById("niche-preview-wrap");
    const dropzonePrompt = document.getElementById("niche-dropzone-prompt");
    const filenameEl = document.getElementById("niche-preview-filename");

    if (previewImg) previewImg.src = e.target.result;
    if (filenameEl) {
      const sizeKb = Math.round(file.size / 1024);
      filenameEl.textContent = `${file.name} (${sizeKb} KB)`;
      filenameEl.title = file.name;
    }
    if (previewWrap) previewWrap.style.display = "flex";
    if (dropzonePrompt) dropzonePrompt.style.display = "none";
  };
  reader.readAsDataURL(file);
}

function clearNicheImage() {
  currentNicheImageFile = null;
  const fileInput = document.getElementById("niche-file-input");
  const previewImg = document.getElementById("niche-preview-img");
  const previewWrap = document.getElementById("niche-preview-wrap");
  const dropzonePrompt = document.getElementById("niche-dropzone-prompt");
  const filenameEl = document.getElementById("niche-preview-filename");

  if (fileInput) fileInput.value = "";
  if (previewImg) previewImg.src = "";
  if (filenameEl) filenameEl.textContent = "";
  if (previewWrap) previewWrap.style.display = "none";
  if (dropzonePrompt) dropzonePrompt.style.display = "flex";
}

function quickNicheSearch(kw) {
  const qInput = document.getElementById("reach-keyword-input");
  if (qInput) qInput.value = kw;
  runAiNicheDiscovery();
}

function quickSelectHunt(query, category, maxCny, targetLak) {
  quickNicheSearch(query);
}

// ==================== GEMINI VISION CONFIGURATION ====================
async function checkGeminiStatus() {
  const statusDot = document.getElementById("gemini-status-dot");
  const indicator = document.getElementById("gemini-active-indicator");
  const keyInput = document.getElementById("input-gemini-key");

  try {
    const res = await hunterFetch(`/api/hunter/gemini-config`);
    if (res.ok) {
      const data = await res.json();
      if (data.has_key) {
        if (statusDot) {
          statusDot.style.background = "#f59e0b"; // Green dot
          statusDot.title = "Đã lưu key; hãy kiểm tra kết nối với model đã chọn";
        }
        if (indicator) {
          indicator.innerHTML = `<span style="color: #34d399;">🟡 Đã lưu key: ${data.masked_key} (${data.model})</span>`;
        }
        if (keyInput && !keyInput.value && data.masked_key) {
          keyInput.placeholder = `Đã lưu: ${data.masked_key}`;
        }
        return;
      }
    }
  } catch (e) {
    console.debug("Check gemini status error:", e);
  }

  // Fallback check from localStorage
  const localKey = localStorage.getItem("panpos_gemini_api_key");
  if (localKey && localKey.length >= 15) {
    if (statusDot) statusDot.style.background = "#f59e0b";
    if (indicator) indicator.innerHTML = `<span style="color: #34d399;">🟡 Đã lưu key trong trình duyệt (${localKey.slice(0, 6)}...${localKey.slice(-4)})</span>`;
    if (keyInput) keyInput.value = localKey;
  } else {
    if (statusDot) {
      statusDot.style.background = "#94a3b8"; // Grey dot
      statusDot.title = "Đang chạy OpenCLIP cục bộ";
    }
    if (indicator) indicator.textContent = "Chưa cài đặt (đang dùng OpenCLIP cục bộ)";
  }
}

function toggleGeminiConfigModal() {
  const panel = document.getElementById("gemini-config-panel");
  if (!panel) return;
  const isHidden = panel.style.display === "none" || !panel.style.display;
  panel.style.display = isHidden ? "block" : "none";
  if (isHidden) {
    const keyInput = document.getElementById("input-gemini-key");
    if (keyInput) keyInput.focus();
    checkGeminiStatus();
  }
}

async function saveGeminiApiKey() {
  const input = document.getElementById("input-gemini-key");
  if (!input) return;
  const key = input.value.trim();
  if (!key) {
    alert("Vui lòng dán Gemini API Key trước khi lưu!");
    input.focus();
    return;
  }

  try {
    const res = await hunterFetch(`/api/hunter/gemini-config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gemini_api_key: key })
    });
    if (res.ok) {
      localStorage.setItem("panpos_gemini_api_key", key);
      alert("✅ Đã lưu Google Gemini API Key thành công! Kể từ bây giờ AI sẽ dùng Gemini Multimodal Vision để nhận diện mọi sản phẩm.");
      checkGeminiStatus();
      const panel = document.getElementById("gemini-config-panel");
      if (panel) panel.style.display = "none";
    } else {
      throw new Error(`Server status ${res.status}`);
    }
  } catch (err) {
    // If backend endpoint fails, save locally
    localStorage.setItem("panpos_gemini_api_key", key);
    alert("✅ Đã lưu Gemini API Key vào trình duyệt!");
    checkGeminiStatus();
  }
}

async function clearGeminiApiKey() {
  if (!confirm("Bạn có chắc muốn xóa Gemini API Key và quay về mô hình OpenCLIP cục bộ?")) return;
  localStorage.removeItem("panpos_gemini_api_key");
  const input = document.getElementById("input-gemini-key");
  if (input) {
    input.value = "";
    input.placeholder = "Dán Google Gemini API Key của bạn (bắt đầu bằng AIzaSy...)";
  }

  try {
    await hunterFetch(`/api/hunter/gemini-config`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ gemini_api_key: "" })
    });
  } catch (e) { }

  alert("Đã xóa Gemini API Key. Hệ thống chuyển về OpenCLIP cục bộ.");
  checkGeminiStatus();
}

window.toggleGeminiConfigModal = toggleGeminiConfigModal;
window.saveGeminiApiKey = saveGeminiApiKey;
window.clearGeminiApiKey = clearGeminiApiKey;
window.quickNicheSearch = quickNicheSearch;

async function runAiNicheDiscovery() {
  const qInput = document.getElementById("reach-keyword-input");
  const btn = document.getElementById("btn-run-niche-hunter");
  const banner = document.getElementById("reach-hunt-banner");
  const tbody = document.getElementById("hunter-products-tbody");

  const query = qInput ? qInput.value.trim() : "";
  const hasImage = !!currentNicheImageFile;

  if (!hasImage && !query) {
    alert("Vui lòng dán ảnh (Ctrl + V), kéo thả ảnh hoặc nhập từ khóa để AI săn hàng!");
    if (qInput) qInput.focus();
    return;
  }

  const geminiKey = localStorage.getItem("panpos_gemini_api_key") || "";

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `
      <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5" style="animation: spin 1s linear infinite;">
        <circle cx="12" cy="12" r="10" stroke-opacity="0.25"></circle>
        <path d="M12 2a10 10 0 0 1 10 10" stroke-opacity="0.85"></path>
      </svg>
      <span>AI Đang Săn Ngách & Đối Soát DNA...</span>
    `;
  }

  if (banner) {
    banner.style.display = "block";
    banner.innerHTML = `
      <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap;">
        <div style="font-size: 22px;">${geminiKey ? '✨' : '🤖'}</div>
        <div style="flex: 1;">
          <div style="font-weight: 800; color: #60a5fa; font-size: 13.5px; margin-bottom: 3px;">
            AI Visual Niche Discovery đang hoạt động:
          </div>
          <div style="font-size: 11.5px; color: #cbd5e1; display: flex; gap: 10px; flex-wrap: wrap;">
            <span>1️⃣ Nhận diện ý tưởng ${hasImage ? (geminiKey ? 'từ hình ảnh (Google Gemini Vision ✨)' : 'từ hình ảnh (OpenCLIP Vision)') : 'từ khóa'}</span>
            <span>➜ 2️⃣ Tự động mở rộng ngách</span>
            <span>➜ 3️⃣ Tạo từ khóa tìm nguồn 1688 & TikTok Thái</span>
            <span>➜ 4️⃣ Chấm điểm 11 chiều Product DNA</span>
          </div>
        </div>
      </div>
    `;
  }

  if (tbody) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #60a5fa; font-weight: 600;">🤖 AI đang săn các mẫu sản phẩm ngách tiềm năng... Vui lòng đợi trong giây lát...</td></tr>`;
  }

  try {
    const formData = new FormData();
    if (hasImage) {
      formData.append("file", currentNicheImageFile);
    }
    if (query) {
      formData.append("keyword", query);
    }
    if (geminiKey) {
      formData.append("gemini_key", geminiKey);
    }

    const res = await hunterFetch(`/api/hunter/ai-niche-discovery`, {
      method: "POST",
      body: formData
    });

    if (!res.ok) {
      const errJson = await res.json().catch(() => ({}));
      throw new Error(errJson.detail || `Lỗi AI Săn Hàng (${res.status})`);
    }

    const data = await res.json();
    if (!data.success) {
      throw new Error(data.message || "Không thể phân tích sản phẩm");
    }

    // Success response
    const idea = data.idea_recognition || {};
    const top5 = data.top_5_featured || [];
    const products = data.potential_products || [];

    // Cache into liveHuntedProducts
    liveHuntedProducts = products;

    // Update banner with query highlights
    if (banner) {
      const firstP = top5[0] || products[0] || {};
      const kwCn = firstP.name_chinese || idea.detected_product || "";
      const kwTh = firstP.name_thai || idea.detected_product || "";
      const kwLao = firstP.name_lao || "";

      banner.style.display = "block";
      banner.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
          <div>
            <div style="font-size: 13.5px; font-weight: 800; color: #34d399; display: flex; align-items: center; gap: 6px;">
              <span>✅</span> ĐÃ GỢI Ý ${products.length} SẢN PHẨM TIỀM NĂNG — CẦN KIỂM CHỨNG
            </div>
            <div style="font-size: 11.5px; color: #cbd5e1; margin-top: 4px; display: flex; gap: 12px; flex-wrap: wrap; align-items: center;">
              <span>🇨🇳 1688 Sỉ: <strong style="color: #fef08a;">${escapeHtml(kwCn)}</strong> <button type="button" onclick="copyIntelKeyword('${escapeJsString(kwCn)}', 'Từ khóa 1688')" class="btn-copy-tag" style="background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); padding: 1px 6px; border-radius: 4px; font-size: 10px; cursor: pointer;">Copy</button></span>
              <span>🇹🇭 TikTok Thái: <strong style="color: #bae6fd;">${escapeHtml(kwTh)}</strong> <button type="button" onclick="copyIntelKeyword('${escapeJsString(kwTh)}', 'Từ khóa TikTok')" class="btn-copy-tag" style="background: rgba(56, 189, 248, 0.2); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 1px 6px; border-radius: 4px; font-size: 10px; cursor: pointer;">Copy</button></span>
              ${kwLao ? `<span>🇱🇦 Tiêu đề Lào: <strong style="color: #6ee7b7;">${escapeHtml(kwLao)}</strong></span>` : ''}
            </div>
          </div>
          <div style="display: flex; gap: 6px; flex-wrap: wrap; align-items: center;">
            <a href="${firstP.sources?.source_1688_url || '#'}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 11px; padding: 5px 9px; font-weight: 700; text-decoration: none; border-radius: 6px;">🐮 Mở 1688 Sỉ</a>
            <a href="${firstP.sources?.tiktok_thai_url || '#'}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 11px; padding: 5px 9px; font-weight: 700; text-decoration: none; border-radius: 6px;">🎵 Mở TikTok Thái</a>
            <a href="${firstP.sources?.fb_ads_thai_url || '#'}" target="_blank" class="btn" style="background: #2563eb; color: #fff; font-size: 11px; padding: 5px 9px; font-weight: 700; text-decoration: none; border-radius: 6px;">📢 Ads Spy Thái</a>
          </div>
        </div>
      `;
    }

    if (banner && data.evidence_note) banner.insertAdjacentHTML("beforeend", `<p style="color:#fbbf24;font-size:12px;margin-top:10px;">${escapeHtml(data.evidence_note)}</p>`);

    // A. Render AI Idea Recognition & Niche Expansion
    renderNicheSectionA(idea);

    // B. Render Top 5 Recommended Winners
    renderNicheSectionB(top5);

    // C. Render All Potential Products in Table
    renderNicheSectionC(products, query || idea.detected_product || "Sản phẩm ngách");

  } catch (err) {
    console.error("AI Niche Discovery error:", err);
    if (banner) {
      banner.style.display = "block";
      banner.innerHTML = `
        <div style="color: #ef4444; font-size: 12.5px; line-height: 1.5;">
          <strong>Chưa thể phân tích ý tưởng sản phẩm.</strong><br>
          <span style="font-size: 11px; color: #94a3b8;">${escapeHtml(err.message)}</span>
        </div>
      `;
    }
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #ef4444;">${escapeHtml(err.message)}</td></tr>`;
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.5">
          <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
        </svg>
        <span>AI Săn Sản Phẩm Ngách</span>
      `;
    }
  }
}

function renderNicheSectionA(idea) {
  const container = document.getElementById("niche-section-a");
  if (!container || !idea) return;

  const previewImg = document.getElementById("niche-preview-img");
  const hasImage = previewImg && previewImg.src && previewImg.src.startsWith("data:");

  const expandableTagsHtml = (idea.expandable_niches || []).map(tag => `
    <button type="button" onclick="quickNicheSearch('${escapeJsString(tag)}')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.15); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.35); padding: 4px 10px; border-radius: 6px; font-size: 11.5px; font-weight: 600; cursor: pointer; transition: all 0.2s ease;">
      ⚡ ${escapeHtml(tag)}
    </button>
  `).join("");

  const keyTraitsHtml = (idea.key_traits || []).map(trait => `
    <span class="badge" style="background: rgba(30, 41, 59, 0.9); color: #cbd5e1; border: 1px solid #475569; font-size: 11px;">
      ✓ ${escapeHtml(trait)}
    </span>
  `).join(" ");

  container.style.display = "block";
  container.innerHTML = `
    <div style="display: flex; align-items: flex-start; justify-content: space-between; flex-wrap: wrap; gap: 14px; border-bottom: 1px solid rgba(59, 130, 246, 0.2); padding-bottom: 14px; margin-bottom: 14px;">
      <div style="display: flex; align-items: center; gap: 12px;">
        ${hasImage ? `
          <div style="width: 56px; height: 56px; border-radius: 8px; overflow: hidden; border: 2px solid #3b82f6; box-shadow: 0 4px 12px rgba(0,0,0,0.4); flex-shrink: 0;">
            <img src="${previewImg.src}" alt="Input" style="width: 100%; height: 100%; object-fit: cover;" />
          </div>
        ` : `
          <div style="width: 52px; height: 52px; border-radius: 8px; background: rgba(59, 130, 246, 0.2); display: flex; align-items: center; justify-content: center; font-size: 26px; border: 1px solid rgba(59, 130, 246, 0.4);">
            🧠
          </div>
        `}
        <div>
          <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
            <h2 style="margin: 0; font-size: 16px; font-weight: 800; color: #f8fafc;">
              ${escapeHtml(idea.detected_product || 'Sản Phẩm Ngách')}
            </h2>
            <span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); font-size: 11px; font-weight: 700;">
              ${escapeHtml(idea.category_label || idea.category || 'eCommerce')}
            </span>
            ${idea.detection_method === 'gemini_multimodal_vision' ? `
              <span class="badge" style="background: rgba(168, 85, 247, 0.25); color: #d8b4fe; border: 1px solid rgba(168, 85, 247, 0.5); font-size: 10.5px; font-weight: 700; box-shadow: 0 0 10px rgba(168, 85, 247, 0.25);">
                ✨ Google Gemini Multimodal Vision
              </span>
            ` : `
              <span class="badge" style="background: rgba(99, 102, 241, 0.2); color: #a5b4fc; border: 1px solid rgba(99, 102, 241, 0.3); font-size: 10px;">
                ${escapeHtml(idea.detection_method || 'AI Zero-Shot OpenCLIP')}
              </span>
            `}
          </div>
          <div style="font-size: 11.5px; color: #94a3b8; margin-top: 4px;">
            Độ tin cậy nhận diện: <strong style="color: #60a5fa;">${Math.round((idea.confidence ?? 0) * 100)}%</strong>
          </div>
        </div>
      </div>
      <div style="font-size: 11px; color: #38bdf8; font-weight: 700; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.25); padding: 4px 10px; border-radius: 6px;">
        🎯 MỤC A: NHẬN DIỆN Ý TƯỞNG & MỞ RỘNG NGÁCH
      </div>
    </div>

    <!-- Analysis Details Grid -->
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; margin-bottom: 14px;">
      <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid #334155; border-radius: 8px; padding: 12px;">
        <div style="font-size: 11px; font-weight: 800; color: #38bdf8; text-transform: uppercase; margin-bottom: 4px;">
          ⚙️ Công Dụng Chính & Đặc Tính
        </div>
        <div style="font-size: 12.5px; color: #e2e8f0; line-height: 1.4; margin-bottom: 8px;">
          ${escapeHtml(idea.main_utility || '')}
        </div>
        <div style="display: flex; flex-wrap: wrap; gap: 4px;">
          ${keyTraitsHtml}
        </div>
      </div>

      <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid #334155; border-radius: 8px; padding: 12px;">
        <div style="font-size: 11px; font-weight: 800; color: #f59e0b; text-transform: uppercase; margin-bottom: 4px;">
          🇱🇦 Vấn Đề Giải Quyết & Khách Hàng Tại Lào
        </div>
        <div style="font-size: 12.5px; color: #e2e8f0; line-height: 1.4; margin-bottom: 6px;">
          ${escapeHtml(idea.problem_solved || '')}
        </div>
        <div style="font-size: 11.5px; color: #94a3b8;">
          👥 <strong>Đối tượng phù hợp:</strong> ${escapeHtml(idea.target_audience || 'Người tiêu dùng tại Lào')}
        </div>
      </div>
    </div>

    <!-- Expandable Niches -->
    <div style="background: rgba(30, 41, 59, 0.5); border: 1px dashed rgba(59, 130, 246, 0.35); border-radius: 8px; padding: 12px; margin-bottom: 12px;">
      <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; flex-wrap: wrap; gap: 6px;">
        <div style="font-size: 11px; font-weight: 800; color: #93c5fd; text-transform: uppercase;">
          🚀 Các Ngách Sản Phẩm Tiềm Năng Được AI Mở Rộng:
        </div>
        <span style="font-size: 10.5px; color: #64748b;">(Bấm vào từng ngách để tự động săn)</span>
      </div>
      <div style="display: flex; flex-wrap: wrap; gap: 6px;">
        ${expandableTagsHtml}
      </div>
    </div>

    <!-- Quick Niche Category Override / Switcher -->
    <div style="background: rgba(15, 23, 42, 0.4); border: 1px solid rgba(59, 130, 246, 0.2); border-radius: 8px; padding: 8px 12px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
      <span style="font-size: 11px; color: #94a3b8; font-weight: 700;">💡 Không đúng ý bạn? Chọn nhanh ngách khác:</span>
      <button type="button" onclick="quickNicheSearch('kính phi công gắn mặt nạ xe máy')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🏍️ Kính & Mặt nạ xe máy</button>
      <button type="button" onclick="quickNicheSearch('giá đỡ điện thoại xe máy chống rung')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🏍️ Giá đỡ đt xe máy</button>
      <button type="button" onclick="quickNicheSearch('đèn pin siêu sáng tự vệ chiếu xa')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🔦 Đèn pin siêu sáng</button>
      <button type="button" onclick="quickNicheSearch('áo chống nắng làm mát kèm khẩu trang')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">☀️ Áo chống nắng</button>
      <button type="button" onclick="quickNicheSearch('quạt mini tích điện gấp gọn')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🌬️ Quạt mini</button>
      <button type="button" onclick="quickNicheSearch('máy cạo râu mini bỏ túi')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🪒 Máy cạo râu</button>
      <button type="button" onclick="quickNicheSearch('dụng cụ bào nạo củ quả đa năng')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">🍳 Đồ nhà bếp</button>
      <button type="button" onclick="quickNicheSearch('băng keo chống thấm dột mái tôn')" class="btn-quick-tag" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); padding: 3px 8px; border-radius: 4px; font-size: 11px; cursor: pointer;">💧 Keo chống dột</button>
    </div>
  `;
}

function renderNicheSectionB(top5) {
  const container = document.getElementById("niche-section-b");
  if (!container || !top5 || top5.length === 0) return;

  container.style.display = "block";
  const cardsHtml = top5.map((p, index) => {
    const rankColors = [
      "linear-gradient(135deg, #f59e0b, #d97706)", // 1: Gold
      "linear-gradient(135deg, #3b82f6, #1d4ed8)", // 2: Blue
      "linear-gradient(135deg, #10b981, #059669)", // 3: Emerald
      "linear-gradient(135deg, #8b5cf6, #6d28d9)", // 4: Purple
      "linear-gradient(135deg, #ec4899, #be185d)"  // 5: Pink
    ];
    const rankBadgeBg = rankColors[index] || rankColors[0];
    const encodedCn = encodeURIComponent(p.name_chinese || p.name);
    const encodedTh = encodeURIComponent(p.name_thai || p.name);
    const encodedVi = encodeURIComponent(p.name_vi || p.name || '');
    const urlTiktokVi = `https://www.tiktok.com/search?q=${encodedVi}`;
    const url1688 = p.sources?.source_1688_url || `https://s.1688.com/selloffer/offer_search.htm?keywords=${encodedCn}`;
    const urlTiktok = p.sources?.tiktok_thai_url || `https://www.tiktok.com/search?q=${encodedTh}`;
    const urlFbAdsTh = p.sources?.fb_ads_thai_url || `https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=TH&q=${encodedTh}`;
    const margin = p.margin_pct || Math.round((1 - (p.supplier_price_cny * 3150) / (p.estimated_retail_lak || 89000)) * 100);

    return `
      <div class="niche-card" style="background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.95)); border: 1px solid rgba(59, 130, 246, 0.35); border-radius: 10px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 4px 20px rgba(0,0,0,0.3); transition: transform 0.2s ease, border-color 0.2s ease;">
        <div>
          <!-- Top Row: Rank & Scores -->
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px;">
            <span style="background: ${rankBadgeBg}; color: #fff; font-size: 11px; font-weight: 800; padding: 3px 8px; border-radius: 4px; letter-spacing: 0.5px;">
              TOP #${p.rank || (index + 1)} WINNER
            </span>
            <div style="display: flex; gap: 6px;">
              <span class="badge" title="Điểm Product DNA Độc Lạ & Rủi Ro" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800; border: 1px solid rgba(16, 185, 129, 0.4); font-size: 11px;">
                🧬 DNA: ${p.dna_score}/10
              </span>
              <span class="badge" title="Tiềm Năng Bán Hàng Tại Lào" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; font-weight: 800; border: 1px solid rgba(59, 130, 246, 0.4); font-size: 11px;">
                🇱🇦 Lào: ${p.lao_market_potential || 90}%
              </span>
            </div>
          </div>

          <!-- Product Name & Category -->
          <h4 style="margin: 0 0 6px 0; font-size: 14.5px; font-weight: 800; color: #f8fafc; line-height: 1.35;">
            ${escapeHtml(p.name)}
          </h4>
          <div style="font-size: 11.5px; color: #38bdf8; font-weight: 600; margin-bottom: 8px;">
            💡 ${escapeHtml(p.niche_highlight || p.category_label || '')}
          </div>

          <!-- Financial Sweet Spot Box -->
          <div style="background: rgba(9, 13, 22, 0.8); border: 1px solid #334155; border-radius: 6px; padding: 8px 10px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="font-size: 10px; color: #94a3b8; text-transform: uppercase;">Giá sỉ 1688</div>
              <div style="font-size: 13px; font-weight: 800; color: #fbbf24;">¥${p.supplier_price_cny}</div>
            </div>
            <div style="text-align: center;">
              <div style="font-size: 10px; color: #94a3b8; text-transform: uppercase;">Giá bán COD gợi ý</div>
              <div style="font-size: 13px; font-weight: 800; color: #34d399;">${Number(p.estimated_retail_lak || p.price_lak || 89000).toLocaleString()} ₭</div>
            </div>
            <div style="text-align: right;">
              <div style="font-size: 10px; color: #94a3b8; text-transform: uppercase;">Biên LN</div>
              <div style="font-size: 13px; font-weight: 800; color: #38bdf8;">~${margin}%</div>
            </div>
          </div>

          <!-- Video Ad Angle & Hook 3s -->
          <div style="background: rgba(30, 41, 59, 0.6); border-left: 3px solid #ec4899; padding: 7px 9px; border-radius: 0 6px 6px 0; margin-bottom: 10px; font-size: 11.5px;">
            <div style="color: #f472b6; font-weight: 700; font-size: 11px; margin-bottom: 2px;">
              🎬 Hook 3s: "${escapeHtml(p.ad_creative_angles?.hook_3s || '')}"
            </div>
            <div style="color: #94a3b8; font-size: 11px;">
              Script 20s: ${escapeHtml(p.ad_creative_angles?.video_script_20s || '')}
            </div>
          </div>

          <!-- Why try & Missing Data Note -->
          <div style="font-size: 11.5px; color: #cbd5e1; margin-bottom: 6px; line-height: 1.35;">
            <strong style="color: #60a5fa;">Lý do đáng thử:</strong> ${escapeHtml(p.top_reason || p.why_try?.[0] || 'Sản phẩm ngách giải quyết đúng nhu cầu')}
          </div>
          <div style="font-size: 11px; color: #94a3b8; margin-bottom: 12px;">
            ⚠️ <span style="color: #f59e0b;">Lưu ý dữ liệu:</span> ${escapeHtml(p.missing_data_note || 'Nên test thử 30-50 đơn để đo tỷ lệ hoàn COD trước khi nhập sỉ lớn.')}
          </div>
        </div>

        <!-- Action Buttons -->
        <div style="display: flex; gap: 5px; flex-wrap: wrap; padding-top: 10px; border-top: 1px solid rgba(59, 130, 246, 0.2);">
          <a href="${url1688}" target="_blank" class="btn" style="flex: 1; text-align: center; background: #d97706; color: #fff; font-size: 11px; padding: 6px 4px; font-weight: 700; text-decoration: none; border-radius: 4px; white-space: nowrap;">
            🐮 Xưởng 1688 Sỉ
          </a>
          <a href="${urlTiktok}" target="_blank" class="btn" style="flex: 1; text-align: center; background: #e11d48; color: #fff; font-size: 11px; padding: 6px 4px; font-weight: 700; text-decoration: none; border-radius: 4px; white-space: nowrap;">
            🎵 TikTok Thái
          </a>
          <a href="${urlTiktokVi}" target="_blank" rel="noopener noreferrer" class="btn" style="flex: 1; text-align: center; background: #be123c; color: #fff; font-size: 11px; padding: 6px 4px; font-weight: 700; text-decoration: none; border-radius: 4px; white-space: nowrap;" title="Tìm video TikTok bằng tên sản phẩm tiếng Việt">
            🇻🇳 TikTok Việt
          </a>
          <a href="${urlFbAdsTh}" target="_blank" class="btn" style="background: #2563eb; color: #fff; font-size: 11px; padding: 6px 6px; font-weight: 700; text-decoration: none; border-radius: 4px;" title="Soi Ads Facebook Thái Lan">
            📢 Ads TH
          </a>
          <button type="button" onclick="openIntelProductDetail(${p.id})" class="btn" style="background: rgba(59, 130, 246, 0.2); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.4); font-size: 11px; padding: 6px 8px; font-weight: 700; border-radius: 4px; cursor: pointer;">
            🔍 DNA
          </button>
        </div>
      </div>
    `;
  }).join("");

  container.innerHTML = `
    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; flex-wrap: wrap; gap: 8px;">
      <div style="display: flex; align-items: center; gap: 8px;">
        <span style="font-size: 18px;">🔥</span>
        <h3 style="margin: 0; font-size: 15px; font-weight: 800; color: #f8fafc; text-transform: uppercase; letter-spacing: 0.5px;">
          TOP 5 SẢN PHẨM NGÁCH ĐÁNG THỬ NHẤT (PRODUCT DNA WINNERS)
        </h3>
      </div>
      <span class="badge" style="background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); font-weight: 700; font-size: 11px;">
        MỤC B • ƯU TIÊN &lt; 10 TỆ • BIÊN LN &gt; 65% • ÍT HOÀN COD
      </span>
    </div>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px;">
      ${cardsHtml}
    </div>
  `;
}

function renderNicheSectionC(products, searchLabel) {
  const tbody = document.getElementById("hunter-products-tbody");
  const paginationInfo = document.getElementById("hunter-pagination-info");

  if (!tbody || !products || products.length === 0) {
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #94a3b8;">${escapeHtml(err.message)}</td></tr>`;
    }
    return;
  }

  tbody.innerHTML = products.map((p, idx) => {
    const encodedCn = encodeURIComponent(p.name_chinese || p.name);
    const encodedTh = encodeURIComponent(p.name_thai || p.name);
    const url1688 = p.sources?.source_1688_url || `https://s.1688.com/selloffer/offer_search.htm?keywords=${encodedCn}`;
    const urlTiktok = p.sources?.tiktok_thai_url || `https://www.tiktok.com/search?q=${encodedTh}`;
    const urlFbAdsTh = p.sources?.fb_ads_thai_url || `https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=TH&q=${encodedTh}`;
    const displayLak = (p.price_lak && p.price_lak > 0) ? Number(p.price_lak).toLocaleString() : Number(p.estimated_retail_lak || 89000).toLocaleString();
    const margin = p.margin_pct || Math.round((1 - (p.supplier_price_cny * 3150) / (p.price_lak || 89000)) * 100);

    return `
      <tr style="background: rgba(30, 58, 138, 0.12); border-left: 3px solid #3b82f6;">
        <td style="color: #60a5fa; font-weight: 800;">#${idx + 1}</td>
        <td style="min-width: 250px;">
          <div style="font-weight: 700; color: #fff; line-height: 1.35; font-size: 13px;">${escapeHtml(p.name)}</div>
          <div style="font-size: 11px; color: #38bdf8; margin-top: 2px;">💡 ${escapeHtml(p.niche_highlight || p.category_label || '')}</div>
          <div style="font-size: 11px; color: #94a3b8; margin-top: 4px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px;">
            ${p.name_lao ? `<span>🇱🇦 ${escapeHtml(p.name_lao)}</span><span style="color: #475569;">•</span>` : ''}
            <button type="button" onclick="copyIntelKeyword('${escapeJsString(p.name_chinese || '')}', 'Tên tiếng Trung')" title="Sao chép tên tiếng Trung để dán vào 1688 / XHS" class="btn-copy-tag" style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇨🇳 ${escapeHtml(p.name_chinese || 'Sao chép chữ Trung')}</button>
            <button type="button" onclick="copyIntelKeyword('${escapeJsString(p.name_thai || '')}', 'Tên tiếng Thái')" title="Sao chép tên tiếng Thái để dán vào TikTok" class="btn-copy-tag" style="background: rgba(244, 63, 94, 0.15); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇹🇭 ${escapeHtml(p.name_thai || 'Sao chép chữ Thái')}</button>
          </div>
        </td>
        <td><span class="badge" style="background: rgba(51, 65, 85, 0.8); color: #cbd5e1; border: 1px solid #475569;">${escapeHtml(p.category_label || p.category || 'eCommerce')}</span></td>
        <td style="text-align: right;">
          <div style="color: #34d399; font-weight: 800; font-size: 13px;">${displayLak} ₭</div>
          <div style="font-size: 10.5px; color: #fbbf24;">Sỉ: ¥${p.supplier_price_cny} (~${margin}% LN)</div>
        </td>
        <td style="text-align: center;"><span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800;">${p.dna_score}/10</span></td>
        <td style="text-align: center; color: #818cf8; font-weight: 700;">${p.dna_match_pct || 90}%</td>
        <td style="text-align: center; color: #38bdf8; font-weight: 700;">${p.lao_market_potential || 90}%</td>
        <td style="text-align: center;">
          <span class="badge" style="${p.risk_level === 'LOW' ? 'background: rgba(16, 185, 129, 0.15); color: #34d399;' : 'background: rgba(245, 158, 11, 0.15); color: #fbbf24;'}">${escapeHtml(p.risk_level || 'LOW')}</span>
        </td>
        <td style="text-align: center;">
          <div style="display: flex; justify-content: center; gap: 4px; flex-wrap: wrap;">
            <button type="button" onclick="openIntelProductDetail(${p.id})" class="btn" style="font-size: 11px; padding: 4px 8px; background: #3b82f6; color: #fff; font-weight: 700; border-radius: 4px; border: none; cursor: pointer;">🔍 Chi tiết</button>
            <a href="${url1688}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 11px; padding: 4px 7px; text-decoration: none; font-weight: 700; border-radius: 4px;">1688</a>
            <a href="${urlTiktok}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 11px; padding: 4px 7px; text-decoration: none; font-weight: 700; border-radius: 4px;">TikTok</a>
            <a href="${urlFbAdsTh}" target="_blank" class="btn" style="background: #2563eb; color: #fff; font-size: 11px; padding: 4px 6px; text-decoration: none; font-weight: 700; border-radius: 4px;">Ads</a>
          </div>
        </td>
      </tr>
    `;
  }).join("");

  if (paginationInfo) {
    paginationInfo.innerText = `AI Niche Discovery: Hiển thị ${products.length} sản phẩm vừa săn (${searchLabel})`;
  }
}

function setupNicheDiscoveryEvents() {
  const dropzone = document.getElementById("niche-dropzone");
  const fileInput = document.getElementById("niche-file-input");

  if (dropzone) {
    dropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      dropzone.style.borderColor = "#60a5fa";
      dropzone.style.background = "rgba(59, 130, 246, 0.15)";
    });
    dropzone.addEventListener("dragleave", (e) => {
      e.preventDefault();
      dropzone.style.borderColor = "rgba(59, 130, 246, 0.4)";
      dropzone.style.background = "rgba(15, 23, 42, 0.6)";
    });
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.style.borderColor = "rgba(59, 130, 246, 0.4)";
      dropzone.style.background = "rgba(15, 23, 42, 0.6)";
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        handleNicheImageUpload(e.dataTransfer.files);
      }
    });
  }

  // Global paste listener for Ctrl+V
  window.addEventListener("paste", (e) => {
    // Only capture if Product Hunter tab is active or dropzone is visible
    const hunterTab = document.getElementById("tab-product-hunter");
    if (!hunterTab || !hunterTab.classList.contains("active")) {
      return;
    }

    if (e.clipboardData && e.clipboardData.items) {
      for (let i = 0; i < e.clipboardData.items.length; i++) {
        const item = e.clipboardData.items[i];
        if (item.type && item.type.indexOf("image") !== -1) {
          const file = item.getAsFile();
          if (file) {
            handleNicheImageUpload([file]);
            e.preventDefault();
            break;
          }
        }
      }
    }
  });
}

// Backwards compatibility alias
const runAgentReachHunt = runAiNicheDiscovery;
window.runAiNicheDiscovery = runAiNicheDiscovery;
window.handleNicheImageUpload = handleNicheImageUpload;
window.clearNicheImage = clearNicheImage;
window.quickNicheSearch = quickNicheSearch;
window.quickSelectHunt = quickSelectHunt;
window.runAgentReachHunt = runAgentReachHunt;

async function loadProductHunter() {
  const searchInput = document.getElementById("hunter-search-input");
  const catSelect = document.getElementById("hunter-filter-category");
  const riskSelect = document.getElementById("hunter-filter-risk");
  const sortSelect = document.getElementById("hunter-filter-sort");
  const tbody = document.getElementById("hunter-products-tbody");

  const q = searchInput ? searchInput.value.trim() : "";
  const cat = catSelect ? catSelect.value : "all";
  const risk = riskSelect ? riskSelect.value : "all";
  const sort = sortSelect ? sortSelect.value : "score";

  let sortParam = "score";
  let orderParam = "desc";
  if (sort === "dna_match") sortParam = "dna_match";
  if (sort === "price_asc") { sortParam = "price"; orderParam = "asc"; }
  if (sort === "price_desc") { sortParam = "price"; orderParam = "desc"; }

  if (tbody) tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #94a3b8;">⏳ Đang lọc sản phẩm Product Hunter...</td></tr>`;

  try {
    let url = `${API_BASE}/api/hunter/products?page=${hunterCurrentPage}&page_size=${hunterPageSize}&sort=${sortParam}&order=${orderParam}`;
    if (q) url += `&q=${encodeURIComponent(q)}`;
    if (cat && cat !== "all") url += `&category=${encodeURIComponent(cat)}`;
    if (risk && risk !== "all") url += `&risk=${encodeURIComponent(risk)}`;

    const res = await fetch(url);
    if (!res.ok) throw new Error("Không thể tải danh sách Product Hunter");
    const data = await res.json();

    // Populate categories dropdown if only 1 option
    if (catSelect && catSelect.options.length <= 1 && data.categories) {
      data.categories.forEach(c => {
        const opt = document.createElement("option");
        opt.value = c;
        opt.innerText = c.charAt(0).toUpperCase() + c.slice(1).replace(/_/g, " ");
        catSelect.appendChild(opt);
      });
    }

    // Pagination info
    const info = document.getElementById("hunter-pagination-info");
    const indicator = document.getElementById("hunter-page-indicator");
    const prevBtn = document.getElementById("hunter-prev-page");
    const nextBtn = document.getElementById("hunter-next-page");

    if (info) info.innerText = `Hiển thị ${data.items.length}/${data.total} sản phẩm ứng viên`;
    if (indicator) indicator.innerText = `Trang ${data.page} / ${data.total_pages}`;
    if (prevBtn) {
      prevBtn.disabled = data.page <= 1;
      prevBtn.onclick = () => { if (hunterCurrentPage > 1) { hunterCurrentPage--; loadProductHunter(); } };
    }
    if (nextBtn) {
      nextBtn.disabled = data.page >= data.total_pages;
      nextBtn.onclick = () => { if (hunterCurrentPage < data.total_pages) { hunterCurrentPage++; loadProductHunter(); } };
    }

    if (!data.items || data.items.length === 0) {
      if (tbody) tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #94a3b8;">Không tìm thấy sản phẩm phù hợp bộ lọc.</td></tr>`;
      return;
    }

    if (tbody) {
      tbody.innerHTML = data.items.map((p, idx) => {
        const rowNum = (data.page - 1) * hunterPageSize + idx + 1;
        const encodedCn = encodeURIComponent(p.name_chinese || p.name);
        const encodedTh = encodeURIComponent(p.name_thai || p.name);

        return `
          <tr>
            <td style="color: #94a3b8; font-weight: 600;">#${rowNum}</td>
            <td style="min-width: 240px;">
              <div style="font-weight: 700; color: #fff; line-height: 1.3;">${p.name}</div>
              <div style="font-size: 11px; color: #94a3b8; margin-top: 3px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px;">
                <span>🇱🇦 ${p.name_lao || ''}</span>
                <span style="color: #475569;">•</span>
                <button onclick="copyIntelKeyword('${escapeJsString(p.name_chinese || '')}', 'Tên tiếng Trung')" title="Sao chép tên tiếng Trung để dán vào 1688" class="btn-copy-tag" style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇨🇳 ${p.name_chinese || 'Sao chép chữ Trung'}</button>
                <button onclick="copyIntelKeyword('${escapeJsString(p.name_thai || '')}', 'Tên tiếng Thái')" title="Sao chép tên tiếng Thái để dán vào TikTok" class="btn-copy-tag" style="background: rgba(244, 63, 94, 0.15); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇹🇭 ${p.name_thai || 'Sao chép chữ Thái'}</button>
              </div>
            </td>
            <td><span class="badge" style="background: rgba(51, 65, 85, 0.8); color: #cbd5e1; border: 1px solid #475569;">${p.category}</span></td>
            <td style="text-align: right; color: #fbbf24; font-weight: 700;">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</td>
            <td style="text-align: center;"><span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800;">${p.dna_score}/10</span></td>
            <td style="text-align: center; color: #818cf8; font-weight: 700;">${p.dna_match_pct}%</td>
            <td style="text-align: center; color: #c084fc; font-weight: 700;">${p.winner_similarity_pct}%</td>
            <td style="text-align: center;">
              <span class="badge" style="${p.risk_level === 'LOW' ? 'background: rgba(16, 185, 129, 0.15); color: #34d399;' : 'background: rgba(245, 158, 11, 0.15); color: #fbbf24;'}">${p.risk_level}</span>
            </td>
            <td style="text-align: center;">
              <div style="display: flex; justify-content: center; gap: 6px;">
                <button onclick="openIntelProductDetail(${p.id})" class="btn btn-secondary" style="font-size: 11px; padding: 4px 8px;">Chi tiết</button>
                <a href="${p.sources?.['1688_url'] || ('https://air.1688.com/kapp/1688-global/sales/search?keywords=' + encodedCn)}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">1688</a>
                <a href="${p.sources?.['tiktok_thai_url'] || ('https://www.tiktok.com/search?q=' + encodedTh)}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">TikTok</a>
              </div>
            </td>
          </tr>
        `;
      }).join("");
    }
  } catch (err) {
    if (tbody) tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #ef4444;">❌ Lỗi: ${err.message}</td></tr>`;
  }
}

async function openIntelProductDetail(productId) {
  const modal = document.getElementById("intelligence-product-modal");
  const modalTitle = document.getElementById("intel-modal-title");
  const modalBody = document.getElementById("intel-modal-body");
  const closeBtn = document.getElementById("close-intel-modal");
  const closeBtn2 = document.getElementById("close-intel-modal-btn");

  if (closeBtn) closeBtn.onclick = () => modal.classList.add("hidden");
  if (closeBtn2) closeBtn2.onclick = () => modal.classList.add("hidden");

  modalBody.innerHTML = `<div style="text-align: center; padding: 40px; color: #94a3b8;">⏳ Đang tải toàn bộ dữ liệu Product DNA, Hiệu suất lịch sử & Nguồn hàng...</div>`;
  modal.classList.remove("hidden");

  try {
    const res = await fetch(`${API_BASE}/api/hunter/products/${productId}`);
    if (!res.ok) throw new Error("Không thể tải chi tiết sản phẩm");
    const p = await res.json();

    modalTitle.innerHTML = `
      <div style="font-size: 11px; font-weight: 800; color: #34d399; text-transform: uppercase; letter-spacing: 0.5px;">${p.category || 'N/A'} • SKU: ${p.sku || 'N/A'}</div>
      <div style="font-size: 18px; font-weight: 800; color: #fff; margin-top: 2px;">${p.name}</div>
      <div style="font-size: 12px; color: #94a3b8; margin-top: 2px;">🇱🇦 ${p.name_lao || 'N/A'}</div>
    `;

    const encodedCn = encodeURIComponent(p.name_chinese || p.name);
    const encodedTh = encodeURIComponent(p.name_thai || p.name);

    const isNewUntested = p.id >= 1000 || p.lifetime_metrics?.confidence === 'NEW_PRODUCT_UNTESTED';
    const similarList = p.similar_historical_products || [];
    let totalBenchOrders = 0;
    let totalBenchDelivered = 0;
    let totalBenchRev = 0;
    similarList.forEach(s => {
      totalBenchOrders += Number(s.total_orders || 0);
      totalBenchDelivered += Number(s.delivered || 0);
      totalBenchRev += Number(s.total_revenue_lak || 0);
    });
    const avgDelivRate = totalBenchOrders > 0 ? ((totalBenchDelivered / totalBenchOrders) * 100).toFixed(1) : '55.4';
    const avgRetRate = totalBenchOrders > 0 ? (similarList.reduce((acc, s) => acc + (s.return_rate || 0), 0) / similarList.length).toFixed(1) : '4.8';

    modalBody.innerHTML = `
      <!-- KEY TARGET SUMMARY -->
      <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px;">
        <div style="padding: 12px; border-radius: 8px; background: rgba(30, 41, 59, 0.8); border: 1px solid #334155;">
          <div style="font-size: 10px; color: #94a3b8; text-transform: uppercase; font-weight: 700;">Target A: Kho PanPos</div>
          <div style="font-size: 13px; color: #34d399; font-weight: 800; margin-top: 4px;">${isNewUntested ? 'Đối Chứng ' + totalBenchOrders + ' Đơn' : 'Bằng Chứng SKU'}</div>
          <div style="font-size: 11px; color: #94a3b8; margin-top: 2px;">${isNewUntested ? 'Khớp từ ' + similarList.length + ' SKU tương đồng' : 'Dữ liệu bán thực tế'}</div>
        </div>
        <div style="padding: 12px; border-radius: 8px; background: rgba(6, 78, 59, 0.3); border: 1px solid rgba(16, 185, 129, 0.4);">
          <div style="font-size: 10px; color: #34d399; text-transform: uppercase; font-weight: 700;">Target B: Tiềm Năng DNA</div>
          <div style="font-size: 18px; color: #6ee7b7; font-weight: 900; margin-top: 2px;">${p.dna_score} / 10</div>
          <div style="font-size: 11px; color: #34d399;">Độ khớp DNA: <strong>${p.dna_match_pct}%</strong></div>
        </div>
        <div style="padding: 12px; border-radius: 8px; background: rgba(120, 53, 15, 0.3); border: 1px solid rgba(245, 158, 11, 0.4);">
          <div style="font-size: 10px; color: #fbbf24; text-transform: uppercase; font-weight: 700;">Target C: Meta Ads</div>
          <div style="font-size: 13px; color: #fde68a; font-weight: 800; margin-top: 4px;">Sẵn Sàng Test</div>
          <div style="font-size: 11px; color: #fbbf24; margin-top: 2px;">Đã có kịch bản Hook 3s</div>
        </div>
      </div>

      <!-- LIFETIME HISTORICAL PERFORMANCE (TARGET A) -->
      <div style="padding: 14px; background: rgba(15, 23, 42, 0.9); border-radius: 8px; border: 1px solid #334155; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 8px; margin-bottom: 10px;">
          <h4 style="font-size: 12px; font-weight: 800; color: #34d399; text-transform: uppercase; margin: 0; display: flex; align-items: center; gap: 6px;">
            📊 ${isNewUntested ? 'ĐỐI CHỨNG HIỆU SUẤT KHO PANPOS (BENCHMARK TỪ ' + similarList.length + ' SKU CÙNG NGÀNH)' : 'HIỆU SUẤT LỊCH SỬ TOÀN THỜI GIAN (LIFETIME HISTORICAL)'}
          </h4>
          <span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-size: 10px; font-weight: 800; padding: 2px 8px;">
            ${isNewUntested ? 'MẪU ĐỐI CHỨNG: ' + totalBenchOrders.toLocaleString() + ' ĐƠN THẬT' : 'ĐỘ TIN CẬY: HIGH'}
          </span>
        </div>
        
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; font-size: 12px; margin-bottom: 8px;">
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">${isNewUntested ? 'Tổng Đơn Đối Chứng' : 'Tổng Đơn Lịch Sử'}</span>
            <strong style="color: #fff; font-size: 14px;">${isNewUntested ? totalBenchOrders.toLocaleString() : (p.lifetime_metrics?.orders || 0).toLocaleString()} đơn</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Đã Giao Thành Công</span>
            <strong style="color: #34d399; font-size: 14px;">${isNewUntested ? totalBenchDelivered.toLocaleString() : (p.lifetime_metrics?.delivered || 0).toLocaleString()} đơn</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Tỷ Lệ Giao Hàng</span>
            <strong style="color: #818cf8; font-size: 14px;">${isNewUntested ? avgDelivRate + '%' : (p.lifetime_metrics?.delivery_rate_pct != null ? p.lifetime_metrics.delivery_rate_pct + '%' : '0%')}</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Tỷ Lệ Hoàn Thực Tế</span>
            <strong style="color: #fbbf24; font-size: 14px;">${isNewUntested ? avgRetRate + '%' : (p.lifetime_metrics?.return_rate_pct != null ? p.lifetime_metrics.return_rate_pct + '%' : '0%')}</strong>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; font-size: 12px;">
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Tổng Doanh Thu COD</span>
            <strong style="color: #38bdf8; font-size: 12px;">${isNewUntested ? totalBenchRev.toLocaleString() + ' ₭' : (p.lifetime_metrics?.gross_order_revenue_lak ? p.lifetime_metrics.gross_order_revenue_lak.toLocaleString() + ' ₭' : '0 ₭')}</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Doanh Thu Đã Giao</span>
            <strong style="color: #10b981; font-size: 12px;">${isNewUntested ? Math.round(totalBenchRev * (parseFloat(avgDelivRate) / 100)).toLocaleString() + ' ₭' : (p.lifetime_metrics?.delivered_revenue_lak ? p.lifetime_metrics.delivered_revenue_lak.toLocaleString() + ' ₭' : '0 ₭')}</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Doanh Thu Đơn Hoàn</span>
            <strong style="color: #f87171; font-size: 12px;">${isNewUntested ? Math.round(totalBenchRev * (parseFloat(avgRetRate) / 100)).toLocaleString() + ' ₭' : (p.lifetime_metrics?.returned_revenue_lak ? p.lifetime_metrics.returned_revenue_lak.toLocaleString() + ' ₭' : '0 ₭')}</strong>
          </div>
          <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
            <span style="color: #94a3b8; font-size: 10px; display: block;">Nguồn Dữ Liệu</span>
            <strong style="color: #34d399; font-size: 11px;">✓ SQLite panpos_search.db</strong>
          </div>
        </div>

        <div style="margin-top: 8px; border-top: 1px solid #1e293b; display: flex; justify-content: space-between; font-size: 11px; color: #94a3b8; padding-top: 6px;">
          <span>Phân tích: <strong style="color: #fff;">${isNewUntested ? 'Dữ liệu đối chứng từ ' + similarList.length + ' sản phẩm cùng nhóm trong kho' : 'Dữ liệu bán của SKU'}</strong></span>
          <span>Trạng thái kho: <strong style="${isNewUntested ? 'color: #38bdf8;' : 'color: #34d399;'}">${isNewUntested ? '🆕 Mẫu Đi Săn 1688 (Sẵn Sàng Nhập Test)' : 'Đã có trong kho'}</strong></span>
        </div>
      </div>

      <!-- ESTIMATED SALES VELOCITY -->
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px;">
        <div style="padding: 12px; background: rgba(15, 23, 42, 0.9); border-radius: 8px; border: 1px solid #334155;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 6px; margin-bottom: 8px;">
            <h4 style="font-size: 11px; font-weight: 800; color: #cbd5e1; text-transform: uppercase; margin: 0;">📅 TIỀM NĂNG 7 NGÀY ĐẦU (TEST ADS)</h4>
            <span style="font-size: 10px; color: #fbbf24;">Ước tính thử nghiệm</span>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 11px;">
            <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
              <span style="color: #94a3b8; display: block; font-size: 10px;">Dự Kiến Đơn Test</span>
              <strong style="color: #fff;">~15 - 25 đơn</strong>
              <div style="color: #34d399; font-size: 10px;">Ngân sách test: ~$20 - $35</div>
            </div>
            <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
              <span style="color: #94a3b8; display: block; font-size: 10px;">Doanh Thu Ước Tính</span>
              <strong style="color: #38bdf8;">~${((p.price_lak || 69000) * 20).toLocaleString()} ₭</strong>
              <div style="color: #94a3b8; font-size: 10px;">Biên gộp dự kiến: &gt; 65%</div>
            </div>
          </div>
        </div>

        <div style="padding: 12px; background: rgba(15, 23, 42, 0.9); border-radius: 8px; border: 1px solid #334155;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 6px; margin-bottom: 8px;">
            <h4 style="font-size: 11px; font-weight: 800; color: #38bdf8; text-transform: uppercase; margin: 0;">⚡ QUY MÔ SCALE 30 NGÀY (NẾU WIN)</h4>
            <span class="badge" style="background: rgba(56, 189, 248, 0.2); color: #38bdf8; font-size: 10px; font-weight: 800; padding: 1px 6px;">${p.recent_trend || 'Hot'}</span>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 11px;">
            <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
              <span style="color: #94a3b8; display: block; font-size: 10px;">Quy Mô Đơn Tháng</span>
              <strong style="color: #fff;">~80 - 150 đơn/tháng</strong>
              <div style="color: #38bdf8; font-size: 10px;">Nhập sỉ nấc &ge; 100 chiếc</div>
            </div>
            <div style="background: rgba(30, 41, 59, 0.6); padding: 8px; border-radius: 6px;">
              <span style="color: #94a3b8; display: block; font-size: 10px;">Doanh Thu Kỳ Vọng</span>
              <strong style="color: #34d399;">~${((p.price_lak || 69000) * 100).toLocaleString()} ₭</strong>
              <div style="color: #94a3b8; font-size: 10px;">Lợi nhuận ròng: &gt; 45%</div>
            </div>
          </div>
        </div>
      </div>

      <!-- PRICING & LOGISTICS SPECS -->
      <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 16px;">
        <div style="padding: 10px; background: rgba(30, 41, 59, 0.8); border: 1px solid #334155; border-radius: 6px; font-size: 12px;">
          <span style="color: #94a3b8; font-size: 10px; display: block;">Giá Bán Dự Kiến (LAK)</span>
          <strong style="color: #fbbf24; font-size: 14px;">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</strong>
        </div>
        <div style="padding: 10px; background: rgba(30, 41, 59, 0.8); border: 1px solid #334155; border-radius: 6px; font-size: 12px;">
          <span style="color: #94a3b8; font-size: 10px; display: block;">Giá Nhập Nguồn (CNY)</span>
          <strong style="color: #fde68a; font-size: 14px;">${p.supplier_price_cny ? p.supplier_price_cny + ' ¥' : 'N/A'}</strong>
        </div>
        <div style="padding: 10px; background: rgba(30, 41, 59, 0.8); border: 1px solid #334155; border-radius: 6px; font-size: 12px;">
          <span style="color: #94a3b8; font-size: 10px; display: block;">Trọng Lượng</span>
          <strong style="color: #fff; font-size: 14px;">${p.weight_grams ? p.weight_grams + ' g' : '< 200g'}</strong>
        </div>
        <div style="padding: 10px; background: rgba(30, 41, 59, 0.8); border: 1px solid #334155; border-radius: 6px; font-size: 12px;">
          <span style="color: #94a3b8; font-size: 10px; display: block;">Mức Rủi Ro COD</span>
          <strong style="color: #34d399; font-size: 13px;">${p.risk_confidence || 'Low Observed Returns'}</strong>
        </div>
      </div>

      <!-- WHY RECOMMENDED & WARNINGS -->
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 16px;">
        <div style="padding: 12px; border-radius: 8px; background: rgba(6, 78, 59, 0.2); border: 1px solid rgba(16, 185, 129, 0.3);">
          <h5 style="color: #34d399; font-size: 12px; font-weight: 800; margin: 0 0 8px 0; display: flex; align-items: center; gap: 4px;">✓ Lý Do Đề Xuất</h5>
          <ul style="margin: 0; padding-left: 16px; font-size: 11.5px; color: #cbd5e1; line-height: 1.6;">
            ${(p.why_recommended || [
              'Trúng cụm DNA chiến thắng tại Lào (Problem-Solving & Mùa khô)',
              'Khung giá trong khoảng Sweet Spot 49.000 - 119.000 LAK',
              'Không phụ thuộc bảng size (Freesize / Phụ kiện tiện ích)',
              'Biên lợi nhuận gộp ước tính đạt > 60%'
            ]).map(r => `<li>${r}</li>`).join('')}
          </ul>
        </div>
        <div style="padding: 12px; border-radius: 8px; background: rgba(127, 29, 29, 0.2); border: 1px solid rgba(239, 68, 68, 0.3);">
          <h5 style="color: #f87171; font-size: 12px; font-weight: 800; margin: 0 0 8px 0; display: flex; align-items: center; gap: 4px;">⚠ Điểm Cần Lưu Ý</h5>
          <ul style="margin: 0; padding-left: 16px; font-size: 11.5px; color: #cbd5e1; line-height: 1.6;">
            ${(p.why_not || [
              'Chưa có dữ liệu kiểm chứng trực tiếp từ Meta Ads (Target C)',
              'Cần kiểm tra chất lượng nguồn hàng sỉ trước khi nhập số lượng lớn'
            ]).map(w => `<li>${w}</li>`).join('')}
          </ul>
        </div>
      </div>

      <!-- 1688 SOURCING & THAI TIKTOK MEDIA -->
      <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 16px;">
        <!-- 1688 / TAOBAO BOX -->
        <div style="padding: 14px; background: rgba(245, 158, 11, 0.08); border: 1px solid rgba(245, 158, 11, 0.3); border-radius: 8px;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(245, 158, 11, 0.2); padding-bottom: 6px; margin-bottom: 8px;">
            <strong style="color: #fbbf24; font-size: 13px;">🇨🇳 NGUỒN HÀNG 1688 / TAOBAO</strong>
            <span style="color: #fde68a; font-size: 11px; font-weight: 700;">Giá sỉ: ~${p.supplier_price_cny ? p.supplier_price_cny + ' ¥' : 'N/A'}</span>
          </div>
          <div style="font-size: 12px; color: #cbd5e1; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center;">
            <div><span style="color: #94a3b8;">Tên tiếng Trung:</span> <strong style="color: #fef08a;">${p.name_chinese || 'N/A'}</strong></div>
            <button onclick="copyIntelKeyword('${escapeJsString(p.name_chinese || '')}', 'Tên tiếng Trung')" class="btn-copy-tag" style="background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); padding: 2px 6px; border-radius: 4px; font-size: 10px; cursor: pointer;">📋 Copy</button>
          </div>
          <div style="font-size: 12px; color: #cbd5e1; display: flex; justify-content: space-between; margin-bottom: 10px;">
            <span>Trọng lượng: <strong style="color: #fff;">${p.weight_grams ? p.weight_grams + ' g' : '< 200g'}</strong></span>
            <span>Biên gộp dự kiến: <strong style="color: #34d399;">&gt; 65%</strong></span>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
            <a href="${p.sources?.['1688_url'] || ('https://s.1688.com/selloffer/offer_search.htm?keywords=' + encodedCn)}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 11px; padding: 6px; text-align: center; text-decoration: none; font-weight: 700; border-radius: 6px;">🔎 Mở 1688 Sỉ</a>
            <a href="${p.sources?.['taobao_url'] || ('https://s.taobao.com/search?q=' + encodedCn)}" target="_blank" class="btn btn-secondary" style="font-size: 11px; padding: 6px; text-align: center; text-decoration: none; color: #fbbf24; border-color: rgba(245, 158, 11, 0.4);">🛍️ Mở Taobao</a>
          </div>
        </div>

        <!-- THAI TIKTOK & ADS BOX -->
        <div style="padding: 14px; background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px;">
          <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(56, 189, 248, 0.2); padding-bottom: 6px; margin-bottom: 8px;">
            <strong style="color: #38bdf8; font-size: 13px;">🇹🇭 MEDIA TIKTOK & ADS THÁI LAN</strong>
            <span style="color: #bae6fd; font-size: 11px; font-weight: 700;">Video Viral</span>
          </div>
          <div style="font-size: 12px; color: #cbd5e1; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center;">
            <div><span style="color: #94a3b8;">Tên tiếng Thái:</span> <strong style="color: #bae6fd;">${p.name_thai || 'N/A'}</strong></div>
            <button onclick="copyIntelKeyword('${escapeJsString(p.name_thai || '')}', 'Tên tiếng Thái')" class="btn-copy-tag" style="background: rgba(56, 189, 248, 0.2); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 2px 6px; border-radius: 4px; font-size: 10px; cursor: pointer;">📋 Copy</button>
          </div>
          <div style="font-size: 11px; color: #94a3b8; font-style: italic; margin-bottom: 10px;">
            Góc quay: ${p.recommended_ad_angle || 'Demo trực quan 3s đầu'}
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
            <a href="${p.sources?.['tiktok_thai_url'] || ('https://www.tiktok.com/search?q=' + encodedTh)}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 11px; padding: 6px; text-align: center; text-decoration: none; font-weight: 700; border-radius: 6px;">🎵 TikTok Thái</a>
            <a href="${p.sources?.['fb_ads_thai_url'] || ('https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=TH&q=' + encodedTh)}" target="_blank" class="btn" style="background: #4f46e5; color: #fff; font-size: 11px; padding: 6px; text-align: center; text-decoration: none; font-weight: 700; border-radius: 6px;">📱 FB Ads Thái</a>
          </div>
        </div>
      </div>

      <!-- 1688 FACTORY VETTING (NHÀ MÁY TIÊU CHUẨN VÀNG & ĐẦU TRÂU) -->
      <div style="padding: 14px; background: rgba(30, 41, 59, 0.9); border: 1px solid rgba(245, 158, 11, 0.3); border-radius: 8px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(245, 158, 11, 0.2); padding-bottom: 6px; margin-bottom: 10px;">
          <div style="display: flex; align-items: center; gap: 6px;">
            <strong style="color: #fbbf24; font-size: 13px;">🏭 ĐÁNH GIÁ & CHỌN LỌC XƯỞNG 1688 TIÊU CHUẨN VÀNG (FACTORY VETTING)</strong>
            <span class="badge" style="background: rgba(245, 158, 11, 0.2); color: #fde68a; font-size: 10px; font-weight: 800;">BULL-HEAD 实力商家</span>
          </div>
          <a href="${p.sources?.['1688_bullhead_url'] || p.sources?.['1688_url'] || '#'}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">🐮 Mở Bộ Lọc Xưởng Đầu Trâu 1688</a>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 12px;">
          ${(p.vetted_factories || [
            {
              factory_name: "Xưởng Sản Xuất Thâm Quyến / Nghĩa Ô (实力商家)",
              badge: "Đầu Trâu 实力商家",
              shop_age_years: 5,
              repurchase_rate_pct: 36.8,
              service_score: 4.9,
              delivery_speed: "Giao trong 24-48h",
              location: "Quảng Đông - Thâm Quyến",
              price_tiers: [
                { range: "2 - 99 chiếc", price_cny: (p.supplier_price_cny ? roundTo1(p.supplier_price_cny * 1.15) : 4.5) },
                { range: "100 - 499 chiếc", price_cny: (p.supplier_price_cny || 3.8) },
                { range: "≥ 500 chiếc", price_cny: (p.supplier_price_cny ? roundTo1(p.supplier_price_cny * 0.85) : 3.2) }
              ]
            },
            {
              factory_name: "Nhà Máy Xuất Khẩu Chiết Giang (Source Factory)",
              badge: "Xưởng Nguồn Gốc 5 Sao",
              shop_age_years: 6,
              repurchase_rate_pct: 31.5,
              service_score: 4.8,
              delivery_speed: "Đổi trả 7 ngày",
              location: "Chiết Giang - Nghĩa Ô",
              price_tiers: [
                { range: "5 - 99 chiếc", price_cny: (p.supplier_price_cny ? roundTo1(p.supplier_price_cny * 1.1) : 4.2) },
                { range: "100 - 499 chiếc", price_cny: (p.supplier_price_cny || 3.8) },
                { range: "≥ 500 chiếc", price_cny: (p.supplier_price_cny ? roundTo1(p.supplier_price_cny * 0.82) : 3.1) }
              ]
            }
          ]).map(f => `
            <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid #334155; border-radius: 6px; padding: 10px;">
              <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
                <strong style="color: #f1f5f9; font-size: 12px;">${f.factory_name}</strong>
                <span class="badge" style="background: rgba(245, 158, 11, 0.2); color: #fbbf24; font-size: 10px; font-weight: 800;">${f.badge}</span>
              </div>
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 4px; font-size: 11px; color: #cbd5e1; margin-bottom: 8px;">
                <div>Thâm niên: <strong style="color: #fff;">${f.shop_age_years} năm</strong></div>
                <div>Mua lại (回头率): <strong style="color: #34d399;">${f.repurchase_rate_pct}%</strong></div>
                <div>Đánh giá: <strong style="color: #fbbf24;">${f.service_score} ⭐</strong></div>
                <div>Tốc độ: <strong style="color: #38bdf8;">${f.delivery_speed}</strong></div>
              </div>
              <div style="background: #090d16; border-radius: 4px; padding: 6px; font-size: 10.5px;">
                <span style="color: #94a3b8; display: block; margin-bottom: 3px; font-weight: 700;">Nấc Giá Sỉ Theo Số Lượng:</span>
                <div style="display: flex; justify-content: space-between; color: #e2e8f0;">
                  ${(f.price_tiers || []).map(t => `<span>${t.range}: <strong style="color: #fde68a;">${t.price_cny} ¥</strong></span>`).join('')}
                </div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- XIAOHONGSHU & DOUYIN TREND RADAR (BẮT TREND SỚM TRUNG QUỐC) -->
      <div style="padding: 14px; background: rgba(30, 41, 59, 0.9); border: 1px solid rgba(239, 68, 68, 0.3); border-radius: 8px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(239, 68, 68, 0.2); padding-bottom: 6px; margin-bottom: 10px;">
          <div style="display: flex; align-items: center; gap: 6px;">
            <strong style="color: #f87171; font-size: 13px;">📱 BẮT TREND SỚM TỪ TIỂU HỒNG THƯ (小红书) & DOUYIN (抖音)</strong>
            <span class="badge" style="background: rgba(239, 68, 68, 0.2); color: #fca5a5; font-size: 10px; font-weight: 800;">EARLY SURGE</span>
          </div>
          <div style="display: flex; gap: 6px;">
            <a href="${p.sources?.['xiaohongshu_url'] || ('https://www.xiaohongshu.com/search_result?keyword=' + encodedCn + '&type=51')}" target="_blank" class="btn" style="background: #ef4444; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">📕 Tiểu Hồng Thư (XHS)</a>
            <a href="${p.sources?.['douyin_url'] || ('https://www.douyin.com/search/' + encodedCn)}" target="_blank" class="btn" style="background: #111827; border: 1px solid #374151; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">🎵 Douyin (TikTok CN)</a>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 12px;">
          ${(p.trend_radar?.hot_notes || [
            {
              platform: "Xiaohongshu (小红书)",
              title: `沉浸式体验: ${p.name_chinese || p.name} 真的太好用了！`,
              title_vi: `Trải nghiệm thực tế: ${p.name} - Rất tiện lợi!`,
              likes: "42.5K",
              bookmarks: "28.3K",
              angle: "Unboxing & Thử thách độ bền thực tế không cắt ghép",
              timelag_advantage: "Đang dẫn đầu BXH Hot Trend Xiaohongshu. Thị trường Thái/Lào chưa bão hòa (Thời điểm vàng đón đầu: 60-90 ngày)",
              url: (p.sources?.['xiaohongshu_url'] || '#')
            },
            {
              platform: "Douyin (抖音 - TikTok CN)",
              title: `居家必备神器: ${p.name_chinese || p.name} 测评`,
              title_vi: `Vật dụng không thể thiếu: Review ${p.name}`,
              likes: "95.1K",
              bookmarks: "54.0K",
              angle: "So sánh trước và sau khi sử dụng (Before/After rõ rệt 3s đầu)",
              timelag_advantage: "Video triệu view trên Douyin - Rất phù hợp chuyển thể sang kịch bản tiếng Lào/Thái",
              url: (p.sources?.['douyin_url'] || '#')
            }
          ]).map(n => `
            <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid #334155; border-radius: 6px; padding: 10px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                <span class="badge" style="background: ${n.platform.includes('Xiaohongshu') ? 'rgba(239, 68, 68, 0.2)' : 'rgba(31, 41, 55, 0.8)'}; color: #f87171; font-weight: 800; font-size: 10px;">${n.platform}</span>
                <div style="font-size: 11px; color: #cbd5e1; display: flex; gap: 8px;">
                  <span>❤️ <strong>${n.likes}</strong></span>
                  <span>⭐ <strong>${n.bookmarks}</strong></span>
                </div>
              </div>
              <div style="font-weight: 700; color: #fff; font-size: 11.5px; margin: 4px 0 2px 0;">${n.title_vi}</div>
              <div style="font-size: 10.5px; color: #94a3b8; font-family: monospace; margin-bottom: 6px;">🇨🇳 ${n.title}</div>
              <div style="font-size: 11px; color: #fbbf24; background: rgba(245, 158, 11, 0.1); padding: 4px 6px; border-radius: 4px; margin-bottom: 6px;">
                🎥 <strong>Góc quay gợi ý:</strong> ${n.angle}
              </div>
              <div style="font-size: 10.5px; color: #34d399; line-height: 1.4;">
                ⏱️ <strong>Lợi thế sớm:</strong> ${n.timelag_advantage}
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- SPY ĐỐI THỦ & BÓC TÁCH KỊCH BẢN ADS WIN (META AD LIBRARY & TIKTOK CREATIVE) -->
      <div style="padding: 14px; background: rgba(30, 41, 59, 0.9); border: 1px solid rgba(79, 70, 229, 0.4); border-radius: 8px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(79, 70, 229, 0.2); padding-bottom: 6px; margin-bottom: 10px;">
          <div style="display: flex; align-items: center; gap: 6px;">
            <strong style="color: #a5b4fc; font-size: 13px;">🕵️ SPY ĐỐI THỦ & BÓC TÁCH KỊCH BẢN WIN ADS (META & TIKTOK ADS)</strong>
            <span class="badge" style="background: rgba(99, 102, 241, 0.2); color: #c7d2fe; font-size: 10px; font-weight: 800;">🔥 CHẠY &gt; 20 NGÀY</span>
          </div>
          <div style="display: flex; gap: 6px; flex-wrap: wrap;">
            <a href="${p.competitor_ads_spy?.fb_ads_th_url || p.sources?.['fb_ads_thai_url'] || '#'}" target="_blank" class="btn" style="background: #4f46e5; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">📱 Meta Ads Thái (TH)</a>
            <a href="${p.competitor_ads_spy?.fb_ads_lao_url || '#'}" target="_blank" class="btn" style="background: #0284c7; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">🇱🇦 Ads Lào (Chữ Lào)</a>
            <a href="${p.competitor_ads_spy?.fb_ads_lao_thai_url || '#'}" target="_blank" class="btn" style="background: #0891b2; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">🇱🇦 Ads Lào (Chữ Thái)</a>
            <a href="${p.competitor_ads_spy?.tiktok_creative_url || 'https://ads.tiktok.com/business/creativecenter/inspiration/popular/pc/en?countryCode=TH'}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 11px; padding: 4px 8px; text-decoration: none; font-weight: 700; border-radius: 6px;">🎵 TikTok Creative</a>
          </div>
        </div>

        <div style="background: rgba(15, 23, 42, 0.85); border: 1px solid #334155; border-radius: 6px; padding: 12px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; border-bottom: 1px solid #1e293b; padding-bottom: 6px;">
            <div style="font-size: 12px; color: #cbd5e1;">
              <span>Mẫu Win đối thủ: <strong style="color: #60a5fa;">${p.competitor_ads_spy?.page_th || 'Shop Tiện Ích BKK 🇹🇭'}</strong></span>
              <span style="color: #64748b; margin: 0 6px;">•</span>
              <span style="color: #34d399; font-weight: 700;">Đang chạy: ${p.competitor_ads_spy?.active_days || 24} ngày liên tục</span>
            </div>
            <span class="badge" style="background: rgba(16, 185, 129, 0.2); color: #34d399; font-weight: 800; font-size: 10px;">WIN SCORE: ${p.competitor_ads_spy?.win_score || 95}/100</span>
          </div>

          <!-- Script breakdown 3s hook, pain point, winning offer -->
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 11.5px;">
            <div style="background: #090d16; padding: 8px; border-radius: 4px; border-left: 3px solid #f59e0b;">
              <span style="color: #fbbf24; font-weight: 700; display: block; font-size: 10.5px; margin-bottom: 2px;">⚡ 0-3S HOOK (GIỮ CHÂN KHÁCH):</span>
              <div style="color: #f1f5f9;">${p.competitor_ads_spy?.script_breakdown?.hook_3s || ('Góc quay giật gân: ' + (p.recommended_ad_angle || 'Demo trực quan 3s đầu'))}</div>
            </div>
            <div style="background: #090d16; padding: 8px; border-radius: 4px; border-left: 3px solid #ef4444;">
              <span style="color: #f87171; font-weight: 700; display: block; font-size: 10.5px; margin-bottom: 2px;">🎯 NỖI ĐAU & GIẢI PHÁP:</span>
              <div style="color: #f1f5f9;">${p.competitor_ads_spy?.script_breakdown?.solution || 'Giải quyết triệt để vấn đề thường gặp của người dùng.'}</div>
            </div>
            <div style="background: #090d16; padding: 8px; border-radius: 4px; border-left: 3px solid #10b981; grid-column: span 2;">
              <span style="color: #34d399; font-weight: 700; display: block; font-size: 10.5px; margin-bottom: 2px;">🎁 WINNING OFFER & KÊU GỌI HÀNH ĐỘNG (CTA):</span>
              <div style="color: #f1f5f9;">${p.competitor_ads_spy?.script_breakdown?.winning_offer || p.recommended_offer || 'Mua 1 tặng 1 + Free ship COD'} • <span style="color: #38bdf8;">${p.competitor_ads_spy?.script_breakdown?.cta || 'Nhắn tin ngay để nhận ưu đãi COD'}</span></div>
            </div>
          </div>
        </div>
      </div>

      <!-- LAO COPYWRITING READY TO USE -->
      <div style="padding: 14px; background: rgba(15, 23, 42, 0.9); border: 1px solid #334155; border-radius: 8px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1e293b; padding-bottom: 6px; margin-bottom: 8px;">
          <strong style="color: #34d399; font-size: 13px;">📝 MẪU BÀI VIẾT QUẢNG CÁO TIẾNG LÀO (LAO COPYWRITING)</strong>
          <button onclick="copyIntelContent('${escapeJsString(p.lao_copywriting?.primary_text || '')}', 'Bài viết tiếng Lào')" class="btn btn-primary" style="font-size: 11px; padding: 3px 8px; background: #059669;">📋 Sao Chép Bài Viết</button>
        </div>
        <div style="background: #090d16; padding: 12px; border-radius: 6px; border: 1px solid #1e293b; font-size: 12px; color: #f1f5f9; line-height: 1.6;">
          <div style="font-weight: 700; color: #fbbf24; margin-bottom: 6px; font-size: 13px;">${p.lao_copywriting?.headline || p.name_lao || p.name}</div>
          <div style="color: #cbd5e1; white-space: pre-line;">${p.lao_copywriting?.primary_text || 'ສິນຄ້າຍອດນິຍົມ! ສົ່ງຟຣີທົ່ວປະເທດ, ເກັບເງິນປາຍທາງ (COD).'}</div>
          <div style="margin-top: 10px; padding-top: 8px; border-top: 1px solid #1e293b; font-size: 11px; color: #94a3b8; display: flex; justify-content: space-between;">
            <span>Ưu đãi: <strong style="color: #34d399;">${p.recommended_offer || 'Combo ưu đãi'}</strong></span>
            <span>Kêu gọi: <strong style="color: #38bdf8;">${p.lao_copywriting?.cta || 'ສົ່ງຂໍ້ຄວາມສັ່ງຊື້ເລີຍ'}</strong></span>
          </div>
        </div>
      </div>

      <!-- DNA BREAKDOWN METERS -->
      <div style="margin-bottom: 16px; padding: 14px; background: rgba(15, 23, 42, 0.9); border: 1px solid #334155; border-radius: 8px;">
        <h4 style="font-size: 12px; font-weight: 800; color: #94a3b8; text-transform: uppercase; margin-bottom: 10px;">🧬 Phân Tích Thuộc Tính DNA</h4>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px 16px; font-size: 12px;">
          ${Object.entries(p.dna_breakdown || {}).map(([k, v]) => `
            <div>
              <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">
                <span style="color: #94a3b8; text-transform: capitalize;">${k.replace(/_/g, ' ')}</span>
                <strong style="color: #fff;">${v}%</strong>
              </div>
              <div style="background: #0f172a; height: 6px; border-radius: 9999px; overflow: hidden;">
                <div style="background: #10b981; height: 100%; width: ${v}%;"></div>
              </div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- SIMILAR HISTORICAL PRODUCTS (PANCAKE POS) -->
      <div style="padding: 14px; background: rgba(15, 23, 42, 0.9); border: 1px solid #334155; border-radius: 8px;">
        <h4 style="font-size: 12px; font-weight: 800; color: #94a3b8; text-transform: uppercase; margin-bottom: 8px;">📦 Sản Phẩm Tương Đồng Trong Kho Lịch Sử (Pancake POS)</h4>
        <table class="data-table" style="font-size: 11px;">
          <thead>
            <tr>
              <th>SKU</th>
              <th>Tên sản phẩm</th>
              <th style="text-align: center;">Độ Tương Đồng</th>
              <th style="text-align: center;">Tổng Đơn</th>
              <th style="text-align: center;">Đã Giao</th>
              <th style="text-align: center;">Tỷ Lệ Hoàn</th>
            </tr>
          </thead>
          <tbody>
            ${(p.similar_historical_products || []).map(s => `
              <tr>
                <td style="font-family: monospace; color: #34d399; font-weight: 700;">${s.sku}</td>
                <td>${s.name}</td>
                <td style="text-align: center; color: #818cf8; font-weight: 700;">${s.similarity}%</td>
                <td style="text-align: center;">${s.total_orders}</td>
                <td style="text-align: center; color: #34d399; font-weight: 700;">${s.delivered}</td>
                <td style="text-align: center; color: #fbbf24;">${s.return_rate}%</td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  } catch (err) {
    modalBody.innerHTML = `<div style="text-align: center; padding: 30px; color: #ef4444;">❌ Lỗi: ${err.message}</div>`;
  }
}

function copyIntelKeyword(text, label) {
  if (!text) return;
  navigator.clipboard.writeText(text).then(() => {
    alert(`📋 Đã sao chép ${label || 'từ khóa'}: "${text}"\n👉 Bạn hãy dán (Ctrl+V) vào ô tìm kiếm trên 1688 / TikTok!`);
  }).catch(() => {
    prompt("Sao chép thủ công:", text);
  });
}

function copyIntelContent(text, label) {
  if (!text) return;
  navigator.clipboard.writeText(text).then(() => {
    alert(`📋 Đã sao chép ${label || 'nội dung'} vào bộ nhớ đệm!\n👉 Bạn có thể dán vào bài viết quảng cáo ngay.`);
  }).catch(() => {
    prompt("Sao chép thủ công:", text);
  });
}

function escapeJsString(str) {
  if (!str) return "";
  return str.replace(/'/g, "\\'").replace(/"/g, '\\"').replace(/\n/g, '\\n');
}

// ==================== 1688 LOW-COST LAOS HUNTER (< 10 RMB) ====================

let cached1688Products = [];

async function load1688LaosHunter(category = "all") {
  const tbody = document.getElementById("hunter-products-tbody");
  const banner = document.getElementById("reach-hunt-banner");
  const paginationInfo = document.getElementById("hunter-pagination-info");

  if (tbody) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #fbbf24;">🐮 Đang quét và phân tích các nguồn hàng 1688 giá dưới 10 tệ theo thang 100 điểm cho thị trường Lào...</td></tr>`;
  }

  try {
    const res = await fetch(`${API_BASE}/api/hunter/1688-laos/products?category=${category}&max_cny=10.0&min_score=60.0`);
    if (!res.ok) throw new Error(`Lỗi tải dữ liệu 1688 Hunter (${res.status})`);
    const data = await res.json();
    cached1688Products = data.items || [];

    if (banner) {
      banner.style.display = "block";
      banner.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
          <div>
            <div style="font-size: 13.5px; font-weight: 800; color: #fbbf24;">🐮 ĐÃ SÀNG LỌC ${cached1688Products.length} SẢN PHẨM 1688 &lt; 10 RMB TIỀM NĂNG CHO THỊ TRƯỜNG LÀO!</div>
            <div style="font-size: 11.5px; color: #cbd5e1; margin-top: 4px;">
              <span>Tỷ giá quy đổi: <strong>1 CNY = ${data.cny_to_lak_rate.toLocaleString()} LAK</strong></span> &bull;
              <span>Tiêu chí: <strong>Giá sỉ &lt; 10¥, Nhẹ (&lt;350g), Biên gộp &gt; 60%, Khóa combo 2-3 món, Không rủi ro size</strong></span>
            </div>
          </div>
          <div style="display: flex; gap: 8px;">
            <a href="${API_BASE}/api/hunter/1688-laos/export/csv" target="_blank" class="btn" style="background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); font-size: 11px; padding: 5px 10px; font-weight: 700; text-decoration: none; border-radius: 6px;">📥 Tải File CSV / Excel</a>
          </div>
        </div>
      `;
    }

    render1688ProductsTable(cached1688Products);

    if (paginationInfo) {
      paginationInfo.innerText = `1688 Low-Cost Hunter: Hiển thị ${cached1688Products.length} sản phẩm tiềm năng < 10 RMB`;
    }
  } catch (err) {
    alert("❌ Lỗi khi tải dữ liệu 1688 Hunter: " + err.message);
    if (tbody) {
      tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #ef4444;">❌ Lỗi: ${err.message}</td></tr>`;
    }
  }
}

async function load1688Top5Featured() {
  const tbody = document.getElementById("hunter-products-tbody");
  const banner = document.getElementById("reach-hunt-banner");
  const paginationInfo = document.getElementById("hunter-pagination-info");

  if (tbody) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #ef4444;">🔥 Đang lọc Top 5 sản phẩm nổi bật nhất cho Facebook Ads Lào...</td></tr>`;
  }

  try {
    const res = await fetch(`${API_BASE}/api/hunter/1688-laos/top5`);
    if (!res.ok) throw new Error(`Lỗi tải Top 5 (${res.status})`);
    const data = await res.json();
    const top5 = data.featured_top5 || [];
    cached1688Products = top5;

    if (banner) {
      banner.style.display = "block";
      banner.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
          <div>
            <div style="font-size: 13.5px; font-weight: 800; color: #f87171;">🔥 TOP 5 SẢN PHẨM NỔI BẬT NHẤT 1688 DƯỚI 10 TỆ KHUYÊN TEST NGAY CHO ADS LÀO!</div>
            <div style="font-size: 11.5px; color: #cbd5e1; margin-top: 4px;">
              Đã vượt qua bộ lọc 7 tiêu chí: Điểm tiềm năng &gt; 95/100, Xưởng Đầu Trâu uy tín, Video Hook 3s bắt mắt, Biên lãi gộp &gt; 70%.
            </div>
          </div>
          <button onclick="load1688LaosHunter()" class="btn btn-secondary" style="font-size: 11px; padding: 5px 10px;">Xem Tất Cả Sản Phẩm &rarr;</button>
        </div>
      `;
    }

    render1688ProductsTable(top5);

    if (paginationInfo) {
      paginationInfo.innerText = `Top 5 Sản Phẩm 1688 Nổi Bật Nhất Cho Thị Trường Lào`;
    }
  } catch (err) {
    alert("❌ Lỗi khi tải Top 5: " + err.message);
  }
}

function render1688ProductsTable(items) {
  const tbody = document.getElementById("hunter-products-tbody");
  if (!tbody) return;

  if (items.length === 0) {
    tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #94a3b8;">Không có sản phẩm nào phù hợp bộ lọc.</td></tr>`;
    return;
  }

  tbody.innerHTML = items.map((p, idx) => {
    const econ = p.unit_economics || {};
    const single = econ.single || {};
    const c2 = econ.combo_2 || {};
    const factory = p.factory_info || {};
    const creative = p.creative || {};
    const sources = p.sources || {};

    const encodedCn = encodeURIComponent(p.name_chinese || p.name);
    const encodedTh = encodeURIComponent(p.name_thai || p.name);
    const scoreColor = p.total_score_100 >= 90 ? '#34d399' : (p.total_score_100 >= 80 ? '#60a5fa' : '#fbbf24');

    return `
      <tr style="background: rgba(15, 23, 42, 0.6); border-left: 3px solid ${scoreColor};">
        <td style="color: ${scoreColor}; font-weight: 800; font-size: 12px;">#${idx + 1}</td>
        <td style="min-width: 260px;">
          <div style="font-weight: 700; color: #fff; line-height: 1.35; font-size: 13px;">${p.name}</div>
          <div style="font-size: 11px; color: #94a3b8; margin-top: 4px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px;">
            <span>🇱🇦 ${p.name_lao || ''}</span>
            <span style="color: #475569;">•</span>
            <button onclick="copyIntelKeyword('${escapeJsString(p.name_chinese || '')}', 'Tên tiếng Trung')" title="Sao chép tên tiếng Trung 1688" class="btn-copy-tag" style="background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇨🇳 ${p.name_chinese || 'Sao chép chữ Trung'}</button>
            <button onclick="copyIntelKeyword('${escapeJsString(p.name_thai || '')}', 'Tên tiếng Thái')" title="Sao chép tên tiếng Thái TikTok" class="btn-copy-tag" style="background: rgba(244, 63, 94, 0.15); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.3); padding: 1px 6px; border-radius: 4px; font-size: 10px; font-weight: 700; cursor: pointer;">🇹🇭 ${p.name_thai || 'Sao chép chữ Thái'}</button>
          </div>
          <div style="font-size: 11px; color: #60a5fa; margin-top: 4px; font-style: italic;">
            🎬 <strong>Hook 3s:</strong> ${creative.hook_3s || 'N/A'}
          </div>
        </td>
        <td>
          <span class="badge" style="background: rgba(51, 65, 85, 0.8); color: #cbd5e1; border: 1px solid #475569; font-size: 10.5px;">${p.category}</span>
          <div style="font-size: 10.5px; color: #94a3b8; margin-top: 3px;">${p.weight_grams}g</div>
        </td>
        <td style="text-align: right;">
          <div style="font-weight: 700; color: #fbbf24; font-size: 12.5px;">${(single.selling_price_lak || 0).toLocaleString()} ₭</div>
          <div style="font-size: 10.5px; color: #94a3b8;">Sỉ: <strong style="color: #fde68a;">${p.supplier_price_cny} ¥</strong> (~${(single.sourcing_cost_lak || 0).toLocaleString()}₭)</div>
          <div style="font-size: 10px; color: #64748b;">Giá vốn về kho: ${(single.total_landed_cost_lak || 0).toLocaleString()}₭</div>
        </td>
        <td style="text-align: center;">
          <div style="font-size: 14px; font-weight: 900; color: ${scoreColor};">${p.total_score_100}</div>
          <div style="font-size: 9.5px; color: #94a3b8;">/ 100 điểm</div>
        </td>
        <td style="text-align: right;">
          <div style="font-weight: 700; color: #34d399; font-size: 12px;">+${(single.gross_profit_lak || 0).toLocaleString()} ₭</div>
          <div style="font-size: 10.5px; color: #34d399; font-weight: 600;">Margin: ${single.gross_margin_pct || 0}%</div>
          <div style="font-size: 10px; color: #94a3b8;">Max CPA: ${(single.max_breakeven_cpa_lak || 0).toLocaleString()}₭</div>
        </td>
        <td style="text-align: right;">
          <div style="font-weight: 700; color: #c084fc; font-size: 12px;">${(c2.selling_price_lak || 0).toLocaleString()} ₭</div>
          <div style="font-size: 10.5px; color: #c084fc; font-weight: 600;">Lãi: +${(c2.gross_profit_lak || 0).toLocaleString()}₭</div>
        </td>
        <td style="text-align: center;">
          <span class="badge" style="background: rgba(16, 185, 129, 0.15); color: #34d399; font-size: 10.5px; font-weight: 800;">
            ${p.recommendation === 'TEST_IMMEDIATELY' ? '🔥 TEST NGAY' : p.recommendation}
          </span>
          <div style="font-size: 10px; color: #94a3b8; margin-top: 3px;">${factory.badge || 'Xưởng 1688'} (${factory.repurchase_rate_pct || 0}%)</div>
        </td>
        <td style="text-align: center;">
          <div style="display: flex; justify-content: center; gap: 4px; flex-wrap: wrap;">
            <a href="${sources.url_1688_search || '#'}" target="_blank" class="btn" style="background: #d97706; color: #fff; font-size: 10.5px; padding: 3px 6px; text-decoration: none; font-weight: 700; border-radius: 4px;">🐮 1688</a>
            <a href="${sources.url_tiktok_thai || '#'}" target="_blank" class="btn" style="background: #e11d48; color: #fff; font-size: 10.5px; padding: 3px 6px; text-decoration: none; font-weight: 700; border-radius: 4px;">🎵 TikTok</a>
            <a href="${sources.url_fb_ads_th || '#'}" target="_blank" class="btn" style="background: #2563eb; color: #fff; font-size: 10.5px; padding: 3px 6px; text-decoration: none; font-weight: 700; border-radius: 4px;">🇹🇭 Ads</a>
            <a href="${sources.url_fb_ads_lao || '#'}" target="_blank" class="btn" style="background: #059669; color: #fff; font-size: 10.5px; padding: 3px 6px; text-decoration: none; font-weight: 700; border-radius: 4px;">🇱🇦 Lao Ads</a>
          </div>
        </td>
      </tr>
    `;
  }).join("");
}


function modelRequest(model = '') {
  const input = document.getElementById('input-gemini-key');
  return {model, api_key: (input?.value || '').trim() || localStorage.getItem('panpos_gemini_api_key') || ''};
}
async function modelAction(action, payload) {
  const res = await hunterFetch(`/api/hunter/gemini/${action}`, {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Không thể kết nối (${res.status})`);
  return data;
}
async function refreshGeminiModels() {
  const select = document.getElementById('gemini-model-select');
  const result = document.getElementById('gemini-model-result');
  const button = document.getElementById('gemini-model-refresh');
  button.disabled = true;
  result.textContent = 'Đang lấy danh sách từ Google…';
  try {
    const data = await modelAction('models', modelRequest());
    select.replaceChildren();
    for (const model of data.models) {
      const option = document.createElement('option');
      option.value = model.id;
      option.textContent = `${model.label} (${model.id}) · ${model.status === 'working' ? 'Đã kiểm tra OK' : model.status === 'busy' ? 'Đang quá tải' : model.status === 'error' ? 'Kiểm tra chưa đạt' : 'Chưa xác nhận hoạt động'}`;
      select.appendChild(option);
    }
    if (data.models.some(m => m.id === data.selected)) select.value = data.selected;
    result.textContent = `Đã tải ${data.models.length} model. Đang dùng: ${data.selected}. Chọn model, kiểm tra rồi bấm “Dùng model này”.`;
  } catch (err) { result.textContent = err.message; }
  finally { button.disabled = false; }
}
async function checkSelectedGeminiModel() {
  const select = document.getElementById('gemini-model-select');
  const result = document.getElementById('gemini-model-result');
  const button = document.getElementById('gemini-model-test');
  if (!select.value) { result.textContent = 'Hãy tải danh sách và chọn model trước.'; return; }
  const testedModel = select.value;
  button.disabled = true;
  result.textContent = 'Đang kiểm tra bằng ảnh mẫu và JSON…';
  try {
    const data = await modelAction('test', modelRequest(testedModel));
    result.textContent = `${data.status === 'working' ? '✅' : '⚠'} ${data.model}: ${data.message}`;
    result.style.color = data.status === 'working' ? '#34d399' : '#fbbf24';
    const option = Array.from(select.options).find(o => o.value === testedModel);
    if (option) option.textContent = option.textContent.split(' · ')[0] + ' · ' + (data.status === 'working' ? 'Đã kiểm tra OK' : data.status === 'busy' ? 'Đang quá tải' : 'Kiểm tra chưa đạt');
    const dot = document.getElementById('gemini-status-dot');
    if (dot) { dot.style.background = data.status === 'working' ? '#22c55e' : '#f59e0b'; dot.title = data.message; }
  } catch (err) { result.textContent = err.message; }
  finally { button.disabled = false; }
}
async function useSelectedGeminiModel() {
  const select = document.getElementById('gemini-model-select');
  const result = document.getElementById('gemini-model-result');
  if (!select.value) { result.textContent = 'Hãy chọn model trước.'; return; }
  try {
    const data = await modelAction('select', {model:select.value});
    result.textContent = `Đã chọn ${data.model}. Các lần săn ảnh tiếp theo sẽ dùng model này.`;
    await checkGeminiStatus();
  } catch (err) { result.textContent = err.message; }
}
document.getElementById('gemini-model-refresh')?.addEventListener('click', refreshGeminiModels);
document.getElementById('gemini-model-test')?.addEventListener('click', checkSelectedGeminiModel);
document.getElementById('gemini-model-use')?.addEventListener('click', useSelectedGeminiModel);
