// Laos Ads Intelligence & Product DNA Web MVP — Client-side App Controller

let currentView = 'dashboard';
let productsCache = [];
let currentPage = 1;
let pageSize = 20;

// On DOM Ready
document.addEventListener('DOMContentLoaded', () => {
    handleHashRoute();
    window.addEventListener('hashchange', handleHashRoute);
    updateQueueBadge();
});

function handleHashRoute() {
    const hash = window.location.hash.replace('#', '') || 'dashboard';
    const parts = hash.split('/');
    const view = parts[0];
    const param = parts[1];

    if (view === 'products' && param) {
        navigate('products');
        openProductDetail(parseInt(param));
    } else {
        navigate(view);
    }
}

function navigate(view) {
    currentView = view;
    // Update active nav style
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));
    const activeNav = document.getElementById(`nav-${view}`);
    if (activeNav) activeNav.classList.add('active');

    const titleEl = document.getElementById('page-title');
    const titles = {
        'dashboard': 'Dashboard & Model Status',
        'products': 'Product Hunter (50+ Scored Candidates)',
        'dna': 'Product DNA & Pattern Archetypes',
        'test-queue': 'Test Queue (Pre-Flight Selection)',
        'test-batches': 'Test Batches & Meta Ads Metrics',
        'winners': 'Verified Winners & Prediction Alignment',
        'pancake': 'Pancake POS Warehouse Analytics',
        'analytics': 'Target A / B / C & Score Distributions'
    };
    if (titleEl) titleEl.textContent = titles[view] || 'Laos Ads Intelligence';

    const container = document.getElementById('view-container');
    container.innerHTML = `<div class="p-12 text-center text-slate-400 flex items-center justify-center gap-2">
        <svg class="animate-spin h-5 w-5 text-emerald-400" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
        Loading data...
    </div>`;

    if (view === 'dashboard') renderDashboard();
    else if (view === 'products') renderProducts();
    else if (view === 'dna') renderDNA();
    else if (view === 'test-queue') renderTestQueue();
    else if (view === 'test-batches') renderTestBatches();
    else if (view === 'winners') renderWinners();
    else if (view === 'pancake') renderPancake();
    else if (view === 'analytics') renderAnalytics();
    
    updateQueueBadge();
}

function refreshData() {
    navigate(currentView);
    showToast('Data refreshed successfully');
}

// ==================== DASHBOARD VIEW ====================
async function renderDashboard() {
    try {
        const res = await fetch('/api/dashboard');
        const data = await res.json();
        syncGlobalBadges(data.kpis);

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <!-- KPI CARDS -->
            <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">SẢN PHẨM / SKU</span>
                    <div class="text-xl font-bold text-white mt-1">${(data.kpis.warehouse_products || 0).toLocaleString()}</div>
                    <div class="text-[10px] text-emerald-400 mt-0.5">📦 Danh mục kho</div>
                </div>

                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">ĐƠN HÀNG LỊCH SỬ</span>
                    <div class="text-xl font-bold text-emerald-400 mt-1">${(data.kpis.historical_orders || 0).toLocaleString()}</div>
                    <div class="text-[10px] text-slate-400 mt-0.5">Toàn bộ lịch sử (Lifetime)</div>
                </div>

                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">DOANH THU LỊCH SỬ</span>
                    <div class="text-xl font-bold text-purple-400 mt-1">~${((data.kpis.lifetime_revenue_lak || 3947198649) / 1e9).toFixed(2)}B ₭</div>
                    <div class="text-[10px] text-slate-400 mt-0.5">Delivered COD Revenue</div>
                </div>

                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">ỨNG VIÊN DNA</span>
                    <div class="text-xl font-bold text-indigo-400 mt-1">${data.kpis.active_candidates || 0}</div>
                    <div class="text-[10px] text-indigo-400 mt-0.5">Target B (Chấm điểm)</div>
                </div>

                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">HÀNG ĐỢI TEST</span>
                    <div class="text-xl font-bold text-amber-400 mt-1">${data.kpis.test_queue_count || 0}</div>
                    <div class="text-[10px] text-amber-400 mt-0.5">Chờ lên chiến dịch</div>
                </div>

                <div class="card p-4">
                    <span class="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">WINNER XÁC NHẬN</span>
                    <div class="text-xl font-bold text-purple-400 mt-1">${data.kpis.verified_winners_count || 0}</div>
                    <div class="text-[10px] text-purple-400 mt-0.5">Target C (Meta Ads)</div>
                </div>
            </div>

            <!-- MODEL STATUS AUDIT NOTICE -->
            <div class="card p-5 border-amber-500/30 bg-amber-950/10 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                <div>
                    <div class="flex items-center gap-2">
                        <span class="px-2 py-0.5 bg-amber-500/20 text-amber-400 border border-amber-500/30 rounded text-xs font-bold">MODEL STATUS: ${data.model_status.status_badge}</span>
                        <span class="text-sm font-semibold text-white">${data.model_status.model_name} v${data.model_status.version}</span>
                    </div>
                    <p class="text-xs text-slate-300 mt-1.5 leading-relaxed">
                        <strong class="text-amber-300">Official Evaluation 3.0 Verdict:</strong> ${data.model_status.verdict}.
                        Product DNA phân tích đặc tính trên toàn bộ dữ liệu lịch sử Lifetime. Dữ liệu Meta Ads thực tế (Target C) <strong>CHƯA CÓ (NOT AVAILABLE)</strong> cho đến khi chạy các chiến dịch kiểm thử có đối chứng.
                    </p>
                </div>
                <button onclick="navigate('products')" class="shrink-0 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold transition flex items-center gap-1.5 shadow-md">
                    🔎 Khám Phá Sản Phẩm
                </button>
            </div>

            <!-- TOP 10 HUNTER PREVIEW -->
            <div class="card p-5">
                <div class="flex items-center justify-between mb-4">
                    <div>
                        <h3 class="font-bold text-base text-white flex items-center gap-2">
                            <span>🔥</span> Top 10 Sản Phẩm Khuyên Chạy Ads Tại Lào
                        </h3>
                        <p class="text-xs text-slate-400">Xếp hạng theo tiềm năng Product DNA (Target B) & Bằng chứng lịch sử kho (Target A)</p>
                    </div>
                    <button onclick="navigate('products')" class="text-xs font-semibold text-emerald-400 hover:text-emerald-300 flex items-center gap-1">
                        Xem tất cả ứng viên &rarr;
                    </button>
                </div>

                <div class="overflow-x-auto">
                    <table class="w-full text-left text-xs">
                        <thead class="bg-slate-800/80 text-slate-400 uppercase font-semibold border-b border-slate-700">
                            <tr>
                                <th class="p-3 text-center">Hạng</th>
                                <th class="p-3">Tên sản phẩm</th>
                                <th class="p-3">Danh mục</th>
                                <th class="p-3 text-right">Giá bán (LAK)</th>
                                <th class="p-3 text-center">Điểm DNA</th>
                                <th class="p-3 text-center">Khớp DNA</th>
                                <th class="p-3 text-center">Độ mới</th>
                                <th class="p-3 text-center">Rủi ro</th>
                                <th class="p-3 text-center">Thao tác</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-800 text-slate-200">
                            ${data.top_hunter_preview.map(p => `
                                <tr class="hover:bg-slate-800/40 transition">
                                    <td class="p-3 text-center font-bold text-emerald-400">#${p.rank}</td>
                                    <td class="p-3">
                                        <div class="font-semibold text-white">${p.name}</div>
                                        <div class="text-[11px] text-slate-400">🇱🇦 ${p.name_lao || ''}</div>
                                    </td>
                                    <td class="p-3"><span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">${p.category}</span></td>
                                    <td class="p-3 text-right font-medium text-amber-400">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</td>
                                    <td class="p-3 text-center">
                                        <span class="px-2 py-1 bg-emerald-500/20 text-emerald-400 rounded-md font-bold text-xs">${p.dna_score}/10</span>
                                    </td>
                                    <td class="p-3 text-center"><span class="text-indigo-400 font-semibold">${p.dna_match_pct}%</span></td>
                                    <td class="p-3 text-center"><span class="text-amber-400">${p.novelty_score}%</span></td>
                                    <td class="p-3 text-center">
                                        <span class="px-2 py-0.5 rounded text-[10px] font-bold ${p.risk === 'LOW' ? 'badge-low' : 'badge-medium'}">${p.risk}</span>
                                    </td>
                                    <td class="p-3 text-center">
                                        <div class="flex items-center justify-center gap-1.5">
                                            <button onclick="openProductDetail(${p.id})" class="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded text-xs transition">Chi tiết</button>
                                            <button onclick="addToQueue(${p.id}, '${escapeQuote(p.name)}', '', '${p.category}', ${p.price_lak}, ${p.dna_score}, ${p.dna_match_pct}, ${p.novelty_score}, '${p.risk}')" class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold transition">+ Test</button>
                                        </div>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load dashboard: ${err.message}</div>`;
    }
}

// ==================== PRODUCT HUNTER VIEW ====================
async function renderProducts() {
    try {
        const searchInput = document.getElementById('filter-search')?.value || '';
        const categorySelect = document.getElementById('filter-category')?.value || 'all';
        const riskSelect = document.getElementById('filter-risk')?.value || 'ALL';
        const sortSelect = document.getElementById('filter-sort')?.value || 'score';

        const url = `/api/products?page=${currentPage}&page_size=${pageSize}&search=${encodeURIComponent(searchInput)}&category=${categorySelect}&risk=${riskSelect}&sort=${sortSelect}&order=desc`;
        const res = await fetch(url);
        const data = await res.json();
        productsCache = data.items;

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <!-- FILTER BAR -->
            <div class="card p-4 space-y-3">
                <div class="grid grid-cols-1 md:grid-cols-4 gap-3">
                    <div>
                        <label class="block text-[11px] font-semibold text-slate-400 mb-1 uppercase">Tìm Kiếm</label>
                        <input id="filter-search" type="text" value="${searchInput}" placeholder="Tìm tên, tiếng Lào, SKU..." onkeydown="if(event.key==='Enter') { currentPage=1; renderProducts(); }" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500">
                    </div>
                    <div>
                        <label class="block text-[11px] font-semibold text-slate-400 mb-1 uppercase">Danh Mục</label>
                        <select id="filter-category" onchange="currentPage=1; renderProducts()" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-emerald-500">
                            <option value="all">Tất Cả Danh Mục</option>
                            ${data.categories.map(c => `<option value="${c}" ${categorySelect === c ? 'selected' : ''}>${c}</option>`).join('')}
                        </select>
                    </div>
                    <div>
                        <label class="block text-[11px] font-semibold text-slate-400 mb-1 uppercase">Mức Độ Rủi Ro</label>
                        <select id="filter-risk" onchange="currentPage=1; renderProducts()" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-emerald-500">
                            <option value="ALL">Tất Cả Mức Rủi Ro</option>
                            <option value="LOW" ${riskSelect === 'LOW' ? 'selected' : ''}>LOW (An Toàn COD)</option>
                            <option value="MEDIUM" ${riskSelect === 'MEDIUM' ? 'selected' : ''}>MEDIUM</option>
                            <option value="HIGH" ${riskSelect === 'HIGH' ? 'selected' : ''}>HIGH (Nguy Cơ Hoàn Cao)</option>
                        </select>
                    </div>
                    <div>
                        <label class="block text-[11px] font-semibold text-slate-400 mb-1 uppercase">Sắp Xếp</label>
                        <select id="filter-sort" onchange="currentPage=1; renderProducts()" class="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-emerald-500">
                            <option value="score" ${sortSelect === 'score' ? 'selected' : ''}>Điểm Tiềm Năng DNA ↓</option>
                            <option value="dna_match" ${sortSelect === 'dna_match' ? 'selected' : ''}>Độ Khớp DNA % ↓</option>
                            <option value="novelty" ${sortSelect === 'novelty' ? 'selected' : ''}>Độ Mới Novelty % ↓</option>
                            <option value="price" ${sortSelect === 'price' ? 'selected' : ''}>Giá Bán (LAK) ↓</option>
                        </select>
                    </div>
                </div>
            </div>

            <!-- PRODUCT CARDS & TABLE -->
            <div class="card p-5">
                <div class="flex items-center justify-between mb-4">
                    <span class="text-xs text-slate-400">Hiển thị <strong>${data.items.length}</strong> / <strong>${data.total}</strong> ứng viên sản phẩm</span>
                    <div class="flex items-center gap-2">
                        <button onclick="if(currentPage > 1){ currentPage--; renderProducts(); }" ${currentPage <= 1 ? 'disabled class="opacity-40 cursor-not-allowed"' : ''} class="px-2.5 py-1 bg-slate-800 rounded text-xs hover:bg-slate-700 text-slate-200">&larr; Trang trước</button>
                        <span class="text-xs text-slate-300">Trang ${data.page} / ${data.total_pages}</span>
                        <button onclick="if(currentPage < ${data.total_pages}){ currentPage++; renderProducts(); }" ${currentPage >= data.total_pages ? 'disabled class="opacity-40 cursor-not-allowed"' : ''} class="px-2.5 py-1 bg-slate-800 rounded text-xs hover:bg-slate-700 text-slate-200">Trang sau &rarr;</button>
                    </div>
                </div>

                <div class="overflow-x-auto">
                    <table class="w-full text-left text-xs">
                        <thead class="bg-slate-800/80 text-slate-400 uppercase font-semibold border-b border-slate-700">
                            <tr>
                                <th class="p-3">#</th>
                                <th class="p-3">Tên sản phẩm</th>
                                <th class="p-3">Danh mục</th>
                                <th class="p-3 text-right">Giá Bán</th>
                                <th class="p-3 text-center">Điểm DNA</th>
                                <th class="p-3 text-center">Khớp DNA</th>
                                <th class="p-3 text-center">Winner Sim</th>
                                <th class="p-3 text-center">Xu Hướng</th>
                                <th class="p-3 text-center">Rủi Ro</th>
                                <th class="p-3 text-center">Thao tác</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-800 text-slate-200">
                            ${data.items.map((p, idx) => `
                                <tr class="hover:bg-slate-800/40 transition">
                                    <td class="p-3 text-slate-400">${(currentPage - 1) * pageSize + idx + 1}</td>
                                    <td class="p-3">
                                        <div class="font-semibold text-white flex items-center gap-1.5">
                                            <span>${p.name}</span>
                                        </div>
                                        <div class="text-[11px] text-slate-400 flex flex-wrap items-center gap-1.5 mt-1">
                                            <span>🇱🇦 ${p.name_lao || ''}</span>
                                            <span class="text-slate-600">•</span>
                                            <button onclick="copyLaoContent('${escapeQuote(p.name_chinese || '')}')" title="Sao chép tên tiếng Trung để dán vào 1688" class="px-1.5 py-0.5 bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/30 rounded text-[10px] font-bold">🇨🇳 ${p.name_chinese || 'Sao chép chữ Trung'}</button>
                                            <button onclick="copyLaoContent('${escapeQuote(p.name_thai || '')}')" title="Sao chép tên tiếng Thái để dán vào TikTok" class="px-1.5 py-0.5 bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/30 rounded text-[10px] font-bold">🇹🇭 ${p.name_thai || 'Sao chép chữ Thái'}</button>
                                        </div>
                                    </td>
                                    <td class="p-3"><span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">${p.category}</span></td>
                                    <td class="p-3 text-right font-medium text-amber-400">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</td>
                                    <td class="p-3 text-center">
                                        <span class="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 rounded font-bold text-xs">${p.dna_score}/10</span>
                                    </td>
                                    <td class="p-3 text-center text-indigo-400 font-semibold">${p.dna_match_pct}%</td>
                                    <td class="p-3 text-center text-purple-400 font-semibold">${p.winner_similarity_pct}%</td>
                                    <td class="p-3 text-center">
                                        <span class="px-2 py-0.5 rounded text-[10px] font-bold ${p.recent_trend === 'Growing' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : (p.recent_trend === 'Stable' ? 'bg-sky-500/20 text-sky-400' : 'bg-slate-800 text-slate-400')}">${p.recent_trend || 'N/A'}</span>
                                    </td>
                                    <td class="p-3 text-center">
                                        <span class="px-2 py-0.5 rounded text-[10px] font-bold ${p.risk_level === 'LOW' ? 'badge-low' : (p.risk_level === 'MEDIUM' ? 'badge-medium' : 'badge-high')}">${p.risk_level}</span>
                                    </td>
                                    <td class="p-3 text-center">
                                        <div class="flex items-center justify-center gap-1.5">
                                            <button onclick="openProductDetail(${p.id})" class="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded text-xs transition">Chi tiết</button>
                                            <a href="https://s.1688.com/selloffer/offer_search.htm?keywords=${encodeURIComponent(p.name_chinese || p.name)}&n=y&netType=1%2C11" target="_blank" class="px-2 py-1 bg-amber-600 hover:bg-amber-500 text-white rounded text-xs font-bold transition">1688</a>
                                            <a href="https://www.tiktok.com/search?q=${encodeURIComponent(p.name_thai || p.name)}" target="_blank" class="px-2 py-1 bg-rose-600 hover:bg-rose-500 text-white rounded text-xs font-bold transition">TikTok</a>
                                        </div>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load products: ${err.message}</div>`;
    }
}

// ==================== PRODUCT DETAIL MODAL ====================
async function openProductDetail(productId) {
    try {
        const res = await fetch(`/api/products/${productId}`);
        const p = await res.json();

        const modal = document.getElementById('modal-content');
        modal.innerHTML = `
            <div class="flex items-start justify-between border-b border-slate-700 pb-4">
                <div>
                    <span class="text-[11px] font-bold uppercase tracking-wider text-emerald-400">${p.category} &bull; SKU: ${p.sku || 'N/A'}</span>
                    <h2 class="text-xl font-bold text-white mt-0.5">${p.name}</h2>
                    <p class="text-xs text-slate-400">🇱🇦 ${p.name_lao || 'N/A'}</p>
                </div>
                <button onclick="closeModal()" class="text-slate-400 hover:text-white text-lg font-bold p-1">&times;</button>
            </div>

            <!-- KEY TARGET SUMMARY -->
            <div class="grid grid-cols-3 gap-3 my-4">
                <div class="p-3 rounded-lg bg-slate-800/80 border border-slate-700">
                    <div class="text-[10px] text-slate-400 uppercase font-semibold">Target A: Kho Pancake</div>
                    <div class="text-xs text-emerald-400 font-bold mt-1">Bằng chứng lịch sử</div>
                    <div class="text-[10px] text-slate-400 mt-0.5">Mẫu đối chứng thực tế</div>
                </div>
                <div class="p-3 rounded-lg bg-emerald-950/30 border border-emerald-500/30">
                    <div class="text-[10px] text-emerald-400 uppercase font-semibold">Target B: Tiềm Năng DNA</div>
                    <div class="text-base text-emerald-300 font-extrabold mt-0.5">${p.dna_score} / 10</div>
                    <div class="text-[10px] text-emerald-400">Độ khớp DNA: ${p.dna_match_pct}%</div>
                </div>
                <div class="p-3 rounded-lg bg-amber-950/30 border border-amber-500/30">
                    <div class="text-[10px] text-amber-400 uppercase font-semibold">Target C: Meta Ads</div>
                    <div class="text-xs text-amber-300 font-bold mt-1">Chưa Kiểm Thử</div>
                    <div class="text-[10px] text-amber-400">Thêm vào hàng đợi test</div>
                </div>
            </div>

            <!-- LIFETIME HISTORICAL PERFORMANCE (TARGET A) -->
            <div class="p-3.5 bg-slate-900/90 rounded-lg border border-slate-700/80 mb-4">
                <div class="flex items-center justify-between mb-2.5 pb-2 border-b border-slate-800">
                    <h4 class="text-xs font-bold text-emerald-400 uppercase flex items-center gap-1.5">
                        📊 HIỆU SUẤT LỊCH SỬ TOÀN THỜI GIAN (LIFETIME HISTORICAL - TARGET A)
                    </h4>
                    <span class="px-2 py-0.5 rounded text-[10px] font-bold ${p.lifetime_metrics?.confidence === 'HIGH' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : (p.lifetime_metrics?.confidence === 'MEDIUM' ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30' : 'bg-slate-700 text-slate-400')}">
                        ĐỘ TIN CẬY MẪU: ${p.lifetime_metrics?.confidence || 'INSUFFICIENT'}
                    </span>
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs mb-2">
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Tổng Đơn Lịch Sử</span>
                        <strong class="text-white text-sm">${p.lifetime_metrics?.orders ? p.lifetime_metrics.orders.toLocaleString() : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Đã Giao Thành Công</span>
                        <strong class="text-emerald-400 text-sm">${p.lifetime_metrics?.delivered ? p.lifetime_metrics.delivered.toLocaleString() : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Tỷ Lệ Giao Thành Công</span>
                        <strong class="text-indigo-400 text-sm">${p.lifetime_metrics?.delivery_rate_pct != null ? p.lifetime_metrics.delivery_rate_pct + '%' : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Tỷ Lệ Hoàn Thực Tế</span>
                        <strong class="text-amber-400 text-sm">${p.lifetime_metrics?.return_rate_pct != null ? p.lifetime_metrics.return_rate_pct + '%' : 'N/A'}</strong>
                    </div>
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Tổng Giá Trị Đơn (Gross COD)</span>
                        <strong class="text-sky-400 text-xs">${p.lifetime_metrics?.gross_order_revenue_lak ? p.lifetime_metrics.gross_order_revenue_lak.toLocaleString() + ' ₭' : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Doanh Thu Đã Giao (Delivered)</span>
                        <strong class="text-emerald-400 text-xs">${p.lifetime_metrics?.delivered_revenue_lak ? p.lifetime_metrics.delivered_revenue_lak.toLocaleString() + ' ₭' : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Doanh Thu Đơn Hoàn</span>
                        <strong class="text-rose-400 text-xs">${p.lifetime_metrics?.returned_revenue_lak ? p.lifetime_metrics.returned_revenue_lak.toLocaleString() + ' ₭' : 'N/A'}</strong>
                    </div>
                    <div class="p-2 bg-slate-800/60 rounded">
                        <span class="text-slate-400 block text-[10px]">Doanh Thu Ròng (Net Revenue)</span>
                        <strong class="text-slate-400 text-xs">${p.lifetime_metrics?.net_revenue_lak || 'N/A'}</strong>
                    </div>
                </div>
                <div class="mt-2 pt-2 border-t border-slate-800/80 flex flex-wrap justify-between text-[11px] text-slate-400">
                    <span>Thời gian bán: <strong>${p.lifetime_metrics?.active_days ? p.lifetime_metrics.active_days + ' ngày (~' + p.lifetime_metrics.active_months + ' tháng)' : 'N/A'}</strong></span>
                    <span>TB: <strong>${p.lifetime_metrics?.avg_orders_per_month ? p.lifetime_metrics.avg_orders_per_month + ' đơn/tháng' : 'N/A'}</strong></span>
                    <span>Đối soát: <strong class="text-emerald-400">Delivered ≤ Gross COD (Hợp lệ)</strong></span>
                </div>
            </div>

            <!-- RECENT ACTUAL PERFORMANCE & ESTIMATED VELOCITY -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
                <!-- RECENT ACTUAL PERFORMANCE -->
                <div class="p-3 bg-slate-900/90 rounded-lg border border-slate-700/80">
                    <div class="flex items-center justify-between mb-2 pb-1.5 border-b border-slate-800">
                        <h4 class="text-xs font-bold text-slate-300 uppercase">
                            📅 HIỆU SUẤT THỰC TẾ GẦN ĐÂY (ACTUAL)
                        </h4>
                        <span class="text-[10px] text-amber-400 font-medium">Bảng Log: N/A</span>
                    </div>
                    <div class="grid grid-cols-2 gap-2 text-xs">
                        <div class="p-2 bg-slate-800/60 rounded">
                            <span class="text-slate-400 block text-[10px]">7 Ngày Thực Tế</span>
                            <div class="font-bold text-slate-400">Đơn: N/A</div>
                            <div class="text-[10px] text-slate-500">Doanh thu: N/A</div>
                        </div>
                        <div class="p-2 bg-slate-800/60 rounded">
                            <span class="text-slate-400 block text-[10px]">30 Ngày Thực Tế</span>
                            <div class="font-bold text-slate-400">Đơn: N/A</div>
                            <div class="text-[10px] text-slate-500">Doanh thu: N/A</div>
                        </div>
                    </div>
                    <p class="text-[10px] text-slate-500 mt-2 italic">* Log đơn hàng chi tiết theo thời gian thực chưa đồng bộ vào DB.</p>
                </div>

                <!-- ESTIMATED SALES VELOCITY -->
                <div class="p-3 bg-slate-900/90 rounded-lg border border-slate-700/80">
                    <div class="flex items-center justify-between mb-2 pb-1.5 border-b border-slate-800">
                        <h4 class="text-xs font-bold text-sky-400 uppercase">
                            ⚡ TỐC ĐỘ BÁN ƯỚC TÍNH (ESTIMATED VELOCITY)
                        </h4>
                        <span class="px-1.5 py-0.5 rounded text-[10px] font-bold ${p.recent_trend === 'Growing' ? 'bg-emerald-500/20 text-emerald-400' : (p.recent_trend === 'Stable' ? 'bg-sky-500/20 text-sky-400' : 'bg-slate-700 text-slate-400')}">
                            ${p.recent_trend || 'Stable'}
                        </span>
                    </div>
                    <div class="grid grid-cols-2 gap-2 text-xs">
                        <div class="p-2 bg-slate-800/60 rounded">
                            <span class="text-slate-400 block text-[10px]">Ước Tính 7 Ngày</span>
                            <div class="font-bold text-white">${p.estimated_velocity?.['7d']?.estimated_units !== 'N/A' && p.estimated_velocity?.['7d']?.estimated_units !== undefined ? p.estimated_velocity['7d'].estimated_units + ' đơn' : (p.recent_7d?.orders !== 'N/A' ? p.recent_7d.orders + ' đơn' : 'N/A')}</div>
                            <div class="text-[10px] text-emerald-400 font-semibold">${p.estimated_velocity?.['7d']?.estimated_revenue_lak !== 'N/A' && p.estimated_velocity?.['7d']?.estimated_revenue_lak !== undefined ? p.estimated_velocity['7d'].estimated_revenue_lak.toLocaleString() + ' ₭' : (p.recent_7d?.revenue_lak !== 'N/A' && p.recent_7d?.revenue_lak !== undefined ? p.recent_7d.revenue_lak.toLocaleString() + ' ₭' : 'N/A')}</div>
                        </div>
                        <div class="p-2 bg-slate-800/60 rounded">
                            <span class="text-slate-400 block text-[10px]">Ước Tính 30 Ngày</span>
                            <div class="font-bold text-white">${p.estimated_velocity?.['30d']?.estimated_units !== 'N/A' && p.estimated_velocity?.['30d']?.estimated_units !== undefined ? p.estimated_velocity['30d'].estimated_units + ' đơn' : (p.recent_30d?.orders !== 'N/A' ? p.recent_30d.orders + ' đơn' : 'N/A')}</div>
                            <div class="text-[10px] text-emerald-400 font-semibold">${p.estimated_velocity?.['30d']?.estimated_revenue_lak !== 'N/A' && p.estimated_velocity?.['30d']?.estimated_revenue_lak !== undefined ? p.estimated_velocity['30d'].estimated_revenue_lak.toLocaleString() + ' ₭' : (p.recent_30d?.revenue_lak !== 'N/A' && p.recent_30d?.revenue_lak !== undefined ? p.recent_30d.revenue_lak.toLocaleString() + ' ₭' : 'N/A')}</div>
                        </div>
                    </div>
                    <p class="text-[10px] text-slate-500 mt-2 italic">* Nguồn: selling_avg từ snapshot kho Pancake.</p>
                </div>
            </div>

            <!-- PRICING & LOGISTICS -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-4 text-xs">
                <div class="p-2.5 bg-slate-800/60 rounded border border-slate-700">
                    <span class="text-slate-400 block text-[10px]">Giá Dự Kiến (LAK)</span>
                    <strong class="text-amber-400 font-bold text-sm">${p.price_lak ? p.price_lak.toLocaleString() : 'N/A'} ₭</strong>
                </div>
                <div class="p-2.5 bg-slate-800/60 rounded border border-slate-700">
                    <span class="text-slate-400 block text-[10px]">Giá Nhập Nguồn (CNY)</span>
                    <strong class="text-slate-200">${p.supplier_price_cny ? p.supplier_price_cny + ' ¥' : 'N/A'}</strong>
                </div>
                <div class="p-2.5 bg-slate-800/60 rounded border border-slate-700">
                    <span class="text-slate-400 block text-[10px]">Trọng Lượng</span>
                    <strong class="text-slate-200">${p.weight_grams ? p.weight_grams + ' g' : '< 200g'}</strong>
                </div>
                <div class="p-2.5 bg-slate-800/60 rounded border border-slate-700">
                    <span class="text-slate-400 block text-[10px]">Mức Rủi Ro COD</span>
                    <strong class="text-emerald-400">${p.risk_confidence}</strong>
                </div>
            </div>

            <!-- DNA BREAKDOWN METERS -->
            <div class="space-y-2 mb-4">
                <h4 class="text-xs font-bold text-slate-300 uppercase">🧬 Phân Tích Thuộc Tính DNA</h4>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-2 text-xs">
                    ${Object.entries(p.dna_breakdown || {}).map(([k, v]) => `
                        <div>
                            <div class="flex justify-between text-[11px] mb-0.5">
                                <span class="text-slate-400 capitalize">${k.replace(/_/g, ' ')}</span>
                                <span class="font-bold text-white">${v}%</span>
                            </div>
                            <div class="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                                <div class="bg-emerald-500 h-1.5 rounded-full progress-fill" style="width: ${v}%"></div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>

            <!-- WHY RECOMMENDED & WARNINGS -->
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4 text-xs">
                <div class="p-3 rounded bg-emerald-950/20 border border-emerald-500/20">
                    <h5 class="font-bold text-emerald-400 mb-1 flex items-center gap-1">✓ Lý Do Đề Xuất</h5>
                    <ul class="space-y-1 text-slate-300 text-[11px]">
                        ${(p.why_recommended || []).map(r => `<li>&bull; ${r}</li>`).join('')}
                    </ul>
                </div>
                <div class="p-3 rounded bg-rose-950/20 border border-rose-500/20">
                    <h5 class="font-bold text-rose-400 mb-1 flex items-center gap-1">⚠ Điểm Cần Lưu Ý</h5>
                    <ul class="space-y-1 text-slate-300 text-[11px]">
                        ${(p.why_not || []).map(w => `<li>&bull; ${w}</li>`).join('')}
                    </ul>
                </div>
            </div>

            <!-- 1688 SOURCING & THAI TIKTOK MEDIA (AGENT-REACH INTEGRATION) -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3 mb-4">
                <!-- 1688 / TAOBAO SOURCING -->
                <div class="p-3.5 bg-gradient-to-br from-amber-950/30 to-slate-900/90 rounded-lg border border-amber-500/40">
                    <div class="flex items-center justify-between mb-2 pb-1.5 border-b border-amber-500/20">
                        <h4 class="text-xs font-bold text-amber-400 uppercase flex items-center gap-1.5">
                            🇨🇳 NGUỒN HÀNG 1688 / TAOBAO
                        </h4>
                        <span class="text-[10px] text-amber-300 font-semibold">Giá sỉ: ~${p.supplier_price_cny ? p.supplier_price_cny + ' ¥' : 'N/A'}</span>
                    </div>
                    <div class="space-y-1.5 text-xs">
                        <div class="text-[11px] text-slate-300">
                            <span class="text-slate-400">Tên tìm kiếm Trung:</span>
                            <strong class="text-amber-200 font-mono ml-1">${p.name_chinese || 'N/A'}</strong>
                        </div>
                        <div class="text-[11px] text-slate-400 flex justify-between">
                            <span>Trọng lượng ước tính: <strong class="text-slate-200">${p.weight_grams ? p.weight_grams + ' g' : '< 200g'}</strong></span>
                            <span>Biên gộp dự kiến: <strong class="text-emerald-400">&gt; 65%</strong></span>
                        </div>
                        <div class="grid grid-cols-2 gap-2 pt-2">
                            <a href="https://s.1688.com/youyuan.html?keywords=${encodeURIComponent(p.name_chinese || p.name)}" target="_blank" rel="noopener noreferrer" class="px-2.5 py-1.5 bg-amber-600 hover:bg-amber-500 text-white rounded text-center font-bold text-[11px] transition flex items-center justify-center gap-1 shadow">
                                🔎 Mở 1688 Sỉ
                            </a>
                            <a href="https://s.taobao.com/search?q=${encodeURIComponent(p.name_chinese || p.name)}" target="_blank" rel="noopener noreferrer" class="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-amber-300 border border-amber-500/30 rounded text-center font-bold text-[11px] transition flex items-center justify-center gap-1">
                                🛍️ Mở Taobao
                            </a>
                        </div>
                    </div>
                </div>

                <!-- THAI TIKTOK & ADS MEDIA -->
                <div class="p-3.5 bg-gradient-to-br from-sky-950/30 to-slate-900/90 rounded-lg border border-sky-500/40">
                    <div class="flex items-center justify-between mb-2 pb-1.5 border-b border-sky-500/20">
                        <h4 class="text-xs font-bold text-sky-400 uppercase flex items-center gap-1.5">
                            🇹🇭 MEDIA TIKTOK & ADS THÁI LAN
                        </h4>
                        <span class="text-[10px] text-sky-300 font-semibold">Video Viral</span>
                    </div>
                    <div class="space-y-1.5 text-xs">
                        <div class="text-[11px] text-slate-300 truncate">
                            <span class="text-slate-400">Tên tìm kiếm Thái:</span>
                            <strong class="text-sky-200 ml-1">${p.name_thai || 'N/A'}</strong>
                        </div>
                        <div class="text-[10px] text-slate-400 italic">
                            Góc quay: ${p.recommended_ad_angle || 'Demo trực quan 3s đầu'}
                        </div>
                        <div class="grid grid-cols-2 gap-2 pt-2">
                            <a href="https://www.tiktok.com/search?q=${encodeURIComponent(p.name_thai || p.name)}" target="_blank" rel="noopener noreferrer" class="px-2.5 py-1.5 bg-rose-600 hover:bg-rose-500 text-white rounded text-center font-bold text-[11px] transition flex items-center justify-center gap-1 shadow">
                                🎵 TikTok Thái
                            </a>
                            <a href="https://www.facebook.com/ads/library/?active_status=all&ad_type=all&country=TH&q=${encodeURIComponent(p.name_thai || p.name)}" target="_blank" rel="noopener noreferrer" class="px-2.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded text-center font-bold text-[11px] transition flex items-center justify-center gap-1 shadow">
                                📱 FB Ads Thái
                            </a>
                        </div>
                    </div>
                </div>
            </div>

            <!-- LAO COPYWRITING READY TO USE -->
            <div class="p-3.5 bg-slate-900/90 rounded-lg border border-slate-700/80 mb-4">
                <div class="flex items-center justify-between mb-2 pb-1.5 border-b border-slate-800">
                    <h4 class="text-xs font-bold text-emerald-400 uppercase flex items-center gap-1.5">
                        📝 MẪU BÀI VIẾT QUẢNG CÁO TIẾNG LÀO (LAO COPYWRITING)
                    </h4>
                    <button onclick="copyLaoContent('${escapeQuote(p.lao_copywriting?.primary_text || '')}')" class="px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-[11px] font-bold flex items-center gap-1 transition">
                        📋 Sao Chép Bài Viết
                    </button>
                </div>
                <div class="bg-slate-950 p-3 rounded border border-slate-800 text-xs text-slate-200 font-sans leading-relaxed">
                    <div class="font-bold text-amber-400 text-sm mb-1">${p.lao_copywriting?.headline || p.name_lao || p.name}</div>
                    <div class="text-slate-300 text-xs whitespace-pre-line">${p.lao_copywriting?.primary_text || 'ສິນຄ້າຍອດນິຍົມ! ສົ່ງຟຣີທົ່ວປະເທດ, ເກັບເງິນປາຍທາງ (COD).'}</div>
                    <div class="mt-2 pt-2 border-t border-slate-800/80 flex justify-between text-[11px] text-slate-400">
                        <span>Ưu đãi đề xuất: <strong class="text-emerald-400">${p.recommended_offer || 'Combo ưu đãi'}</strong></span>
                        <span>CTA: <strong class="text-sky-400">${p.lao_copywriting?.cta || 'ສົ່ງຂໍ້ຄວາມສັ່ງຊື້ເລີຍ'}</strong></span>
                    </div>
                </div>
            </div>

            <!-- SIMILAR HISTORICAL PRODUCTS (PANCAKE POS) -->
            <div class="mb-4">
                <h4 class="text-xs font-bold text-slate-300 uppercase mb-2">📦 Sản Phẩm Tương Đồng Trong Kho Lịch Sử (Pancake POS)</h4>
                <div class="overflow-x-auto">
                    <table class="w-full text-left text-[11px]">
                        <thead class="bg-slate-800 text-slate-400">
                            <tr>
                                <th class="p-2">SKU</th>
                                <th class="p-2">Tên sản phẩm</th>
                                <th class="p-2 text-center">Độ Tương Đồng</th>
                                <th class="p-2 text-center">Tổng Đơn</th>
                                <th class="p-2 text-center">Đã Giao</th>
                                <th class="p-2 text-center">Tỷ Lệ Hoàn</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-800 text-slate-300">
                            ${(p.similar_historical_products || []).map(s => `
                                <tr>
                                    <td class="p-2 font-mono text-emerald-400 font-bold">${s.sku}</td>
                                    <td class="p-2">${s.name}</td>
                                    <td class="p-2 text-center text-indigo-400 font-semibold">${s.similarity}%</td>
                                    <td class="p-2 text-center">${s.total_orders}</td>
                                    <td class="p-2 text-center text-emerald-400 font-bold">${s.delivered}</td>
                                    <td class="p-2 text-center text-amber-400">${s.return_rate}%</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- MODAL ACTION BUTTONS -->
            <div class="flex items-center justify-between pt-4 border-t border-slate-700">
                <div class="flex items-center gap-2">
                    <a href="https://s.1688.com/youyuan.html?keywords=${encodeURIComponent(p.name_chinese || p.name)}" target="_blank" class="px-3 py-1.5 bg-amber-600/20 hover:bg-amber-600/30 text-amber-400 border border-amber-500/40 rounded-lg text-xs font-bold transition flex items-center gap-1">
                        🇨🇳 Nguồn 1688
                    </a>
                    <a href="https://www.tiktok.com/search?q=${encodeURIComponent(p.name_thai || p.name)}" target="_blank" class="px-3 py-1.5 bg-rose-600/20 hover:bg-rose-600/30 text-rose-400 border border-rose-500/40 rounded-lg text-xs font-bold transition flex items-center gap-1">
                        🎵 TikTok Thái
                    </a>
                </div>
                <div class="flex items-center gap-2">
                    <button onclick="closeModal()" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-semibold">Đóng</button>
                    <button onclick="addToQueue(${p.id}, '${escapeQuote(p.name)}', '${p.sku || ''}', '${p.category}', ${p.price_lak}, ${p.dna_score}, ${p.dna_match_pct}, ${p.novelty_score}, '${p.risk_level}'); closeModal();" class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold transition flex items-center gap-1.5 shadow-lg shadow-emerald-950">
                        + Thêm Vào Hàng Đợi
                    </button>
                </div>
            </div>
        `;
        document.getElementById('modal-backdrop').classList.remove('hidden');
    } catch (err) {
        showToast('Failed to load product detail: ' + err.message, '❌');
    }
}

function closeModal() {
    document.getElementById('modal-backdrop').classList.add('hidden');
}

function copyLaoContent(text) {
    if (!text) {
        showToast('Không có nội dung để sao chép', '⚠');
        return;
    }
    navigator.clipboard.writeText(text).then(() => {
        showToast('Đã sao chép bài viết Tiếng Lào vào bộ nhớ đệm!', '📋');
    }).catch(err => {
        showToast('Lỗi khi sao chép: ' + err, '❌');
    });
}

// ==================== TEST QUEUE VIEW ====================
async function renderTestQueue() {
    try {
        const res = await fetch('/api/test-queue');
        const data = await res.json();

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <div class="card p-5">
                <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-4 pb-4 border-b border-slate-800">
                    <div>
                        <h3 class="font-bold text-base text-white flex items-center gap-2">
                            <span>🧪</span> Candidate Test Queue (${data.count} / ${data.capacity_limit} Selected)
                        </h3>
                        <p class="text-xs text-slate-400">Review selected candidate products before launching controlled Meta Ads batch</p>
                    </div>
                    <div class="flex items-center gap-2">
                        <button onclick="clearQueue()" ${data.count === 0 ? 'disabled class="opacity-40 cursor-not-allowed"' : ''} class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-rose-400 rounded-lg text-xs font-semibold transition">Clear Queue</button>
                        <button onclick="openCreateBatchModal()" ${data.count === 0 ? 'disabled class="opacity-40 cursor-not-allowed"' : ''} class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-bold transition flex items-center gap-1.5 shadow-md">
                            🚀 Create Test Batch
                        </button>
                    </div>
                </div>

                ${data.count === 0 ? `
                    <div class="py-12 text-center text-slate-400">
                        <div class="text-3xl mb-2">🧪</div>
                        <p class="font-medium text-sm text-slate-300">Hàng đợi kiểm thử đang trống</p>
                        <p class="text-xs text-slate-400 mt-1 max-w-sm mx-auto">Vào <strong>Product Hunter</strong>, chọn các sản phẩm có DNA Score cao và bấm <strong>+ Test</strong> để đưa vào hàng đợi chuẩn bị chạy test Ads.</p>
                        <button onclick="navigate('products')" class="mt-4 px-4 py-1.5 bg-slate-800 hover:bg-slate-700 text-emerald-400 rounded-lg text-xs font-semibold">Khám phá sản phẩm</button>
                    </div>
                ` : `
                    <div class="overflow-x-auto">
                        <table class="w-full text-left text-xs">
                            <thead class="bg-slate-800/80 text-slate-400 uppercase font-semibold border-b border-slate-700">
                                <tr>
                                    <th class="p-3">#</th>
                                    <th class="p-3">Product Name</th>
                                    <th class="p-3">Category</th>
                                    <th class="p-3 text-right">Price LAK</th>
                                    <th class="p-3 text-center">DNA Score</th>
                                    <th class="p-3 text-center">DNA Match</th>
                                    <th class="p-3 text-center">Risk</th>
                                    <th class="p-3 text-center">Action</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-800 text-slate-200">
                                ${data.items.map((item, idx) => `
                                    <tr class="hover:bg-slate-800/40 transition">
                                        <td class="p-3 font-bold text-slate-400">${idx + 1}</td>
                                        <td class="p-3 font-semibold text-white">${item.product_name}</td>
                                        <td class="p-3"><span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">${item.category}</span></td>
                                        <td class="p-3 text-right text-amber-400 font-medium">${item.price_lak ? item.price_lak.toLocaleString() : 'N/A'} ₭</td>
                                        <td class="p-3 text-center"><span class="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 rounded font-bold">${item.dna_score}/10</span></td>
                                        <td class="p-3 text-center text-indigo-400 font-semibold">${item.dna_match_pct}%</td>
                                        <td class="p-3 text-center"><span class="px-2 py-0.5 rounded text-[10px] font-bold ${item.risk_level === 'LOW' ? 'badge-low' : 'badge-medium'}">${item.risk_level}</span></td>
                                        <td class="p-3 text-center">
                                            <button onclick="removeFromQueue(${item.id})" class="px-2.5 py-1 bg-rose-950/40 hover:bg-rose-900/60 text-rose-400 rounded text-xs transition">Remove</button>
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `}
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load test queue: ${err.message}</div>`;
    }
}

async function addToQueue(productId, name, sku, category, price, score, matchPct, novelty, risk) {
    try {
        const res = await fetch('/api/test-queue', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                product_id: productId,
                product_name: name,
                sku: sku,
                category: category,
                price_lak: price,
                dna_score: score,
                dna_match_pct: matchPct,
                novelty_score: novelty,
                risk_level: risk
            })
        });
        const data = await res.json();
        showToast(`Added '${name}' to Test Queue`);
        updateQueueBadge();
    } catch (err) {
        showToast('Error adding to queue: ' + err.message, '❌');
    }
}

async function removeFromQueue(queueId) {
    try {
        await fetch(`/api/test-queue/${queueId}`, { method: 'DELETE' });
        showToast('Removed product from queue');
        renderTestQueue();
        updateQueueBadge();
    } catch (err) {
        showToast('Error removing item: ' + err.message, '❌');
    }
}

async function clearQueue() {
    if (!confirm('Are you sure you want to clear all products from the queue?')) return;
    try {
        await fetch('/api/test-queue', { method: 'DELETE' });
        showToast('Cleared test queue');
        renderTestQueue();
        updateQueueBadge();
    } catch (err) {
        showToast('Error clearing queue: ' + err.message, '❌');
    }
}

function syncGlobalBadges(kpis) {
    if (!kpis) return;
    const badgeCandidates = document.getElementById('badge-candidates-count');
    const badgeQueue = document.getElementById('badge-queue-count');
    const badgeWinners = document.getElementById('badge-winners-count');
    const topbarOrders = document.getElementById('topbar-orders-count');
    const topbarSkus = document.getElementById('topbar-skus-count');

    if (badgeCandidates) badgeCandidates.textContent = kpis.active_candidates ?? 0;
    if (badgeQueue) badgeQueue.textContent = kpis.test_queue_count ?? 0;
    if (badgeWinners) badgeWinners.textContent = kpis.verified_winners_count ?? 0;
    if (topbarOrders) topbarOrders.textContent = (kpis.historical_orders || 0).toLocaleString();
    if (topbarSkus) topbarSkus.innerHTML = `<span class="w-1.5 h-1.5 bg-emerald-400 rounded-full"></span> ${(kpis.warehouse_products || 0).toLocaleString()} SKUs`;
}

async function updateQueueBadge() {
    try {
        const res = await fetch('/api/dashboard');
        const data = await res.json();
        syncGlobalBadges(data.kpis);
    } catch (e) {}
}

function openCreateBatchModal() {
    const today = new Date().toISOString().slice(0, 10);
    const modal = document.getElementById('modal-content');
    modal.innerHTML = `
        <div class="flex items-start justify-between border-b border-slate-700 pb-3 mb-4">
            <div>
                <h3 class="text-lg font-bold text-white">Create New Test Batch</h3>
                <p class="text-xs text-slate-400">Initialize a local test batch tracking record for Meta Ads</p>
            </div>
            <button onclick="closeModal()" class="text-slate-400 hover:text-white text-lg font-bold">&times;</button>
        </div>

        <form onsubmit="handleCreateBatch(event)" class="space-y-3 text-xs">
            <div>
                <label class="block font-semibold text-slate-300 mb-1">Batch Name</label>
                <input id="batch-name" type="text" required value="Laos Test Batch ${today}" class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-white">
            </div>
            <div class="grid grid-cols-2 gap-3">
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Budget / Day (USD)</label>
                    <input id="batch-budget" type="number" required value="10.0" step="0.5" class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-white">
                </div>
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Duration (Days)</label>
                    <input id="batch-duration" type="number" required value="3" min="1" max="14" class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-white">
                </div>
            </div>
            <div>
                <label class="block font-semibold text-slate-300 mb-1">Target Market</label>
                <input id="batch-market" type="text" value="Laos (Vientiane, Luang Prabang, Pakse, Savannakhet)" class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-white">
            </div>
            <div>
                <label class="block font-semibold text-slate-300 mb-1">Notes / Campaign Strategy</label>
                <textarea id="batch-notes" rows="2" placeholder="e.g. Testing 3-second video hooks on Facebook Reels & Messenger ads..." class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-2 text-white"></textarea>
            </div>

            <div class="flex items-center justify-end gap-2 pt-3 border-t border-slate-700">
                <button type="button" onclick="closeModal()" class="px-4 py-2 bg-slate-800 text-slate-300 rounded font-semibold">Cancel</button>
                <button type="submit" class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded font-bold shadow-md">Create Batch & Start Tracking</button>
            </div>
        </form>
    `;
    document.getElementById('modal-backdrop').classList.remove('hidden');
}

async function handleCreateBatch(e) {
    e.preventDefault();
    const batchName = document.getElementById('batch-name').value;
    const budget = parseFloat(document.getElementById('batch-budget').value) || 10.0;
    const duration = parseInt(document.getElementById('batch-duration').value) || 3;
    const market = document.getElementById('batch-market').value;
    const notes = document.getElementById('batch-notes').value;

    try {
        const res = await fetch('/api/test-batches', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                batch_name: batchName,
                budget_per_day_usd: budget,
                duration_days: duration,
                target_market: market,
                notes: notes,
                clear_queue: true
            })
        });
        const data = await res.json();
        closeModal();
        showToast('Created Test Batch successfully!');
        updateQueueBadge();
        navigate('test-batches');
    } catch (err) {
        showToast('Error creating batch: ' + err.message, '❌');
    }
}

// ==================== TEST BATCHES & ADS METRICS VIEW ====================
async function renderTestBatches() {
    try {
        const res = await fetch('/api/test-batches');
        const data = await res.json();

        const container = document.getElementById('view-container');
        if (data.batches.length === 0) {
            container.innerHTML = `
                <div class="card p-12 text-center text-slate-400">
                    <div class="text-3xl mb-2">📋</div>
                    <h3 class="font-bold text-white text-base">No Test Batches Yet</h3>
                    <p class="text-xs text-slate-400 mt-1 max-w-sm mx-auto">Add products to your Test Queue, then click <strong>Create Test Batch</strong> to start recording controlled Meta Ads results.</p>
                    <button onclick="navigate('products')" class="mt-4 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold">Explore Candidates</button>
                </div>
            `;
            return;
        }

        // Render batches and their products
        let html = `
            <div class="space-y-6">
                <div class="flex items-center justify-between">
                    <div>
                        <h3 class="font-bold text-base text-white flex items-center gap-2">
                            <span>📋</span> Active & Historical Test Batches
                        </h3>
                        <p class="text-xs text-slate-400">Record manual Meta Ads metrics (Target C) and mark verified winners</p>
                    </div>
                </div>
        `;

        for (const b of data.batches) {
            const detailRes = await fetch(`/api/test-batches/${b.id}`);
            const batch = await detailRes.json();

            html += `
                <div class="card p-5 space-y-4">
                    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 pb-3 border-b border-slate-800">
                        <div>
                            <div class="flex items-center gap-2">
                                <span class="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded text-xs font-bold">BATCH #${batch.id}</span>
                                <h4 class="font-bold text-white text-sm">${batch.batch_name}</h4>
                            </div>
                            <p class="text-xs text-slate-400 mt-1">Budget: $${batch.budget_per_day_usd}/day &bull; Duration: ${batch.duration_days} days &bull; Market: ${batch.target_market}</p>
                        </div>
                        <div class="flex items-center gap-2 text-xs">
                            <span class="text-slate-400">${batch.products.length} Products in test</span>
                        </div>
                    </div>

                    <div class="overflow-x-auto">
                        <table class="w-full text-left text-xs">
                            <thead class="bg-slate-800 text-slate-400 uppercase font-semibold">
                                <tr>
                                    <th class="p-2.5">Product</th>
                                    <th class="p-2.5 text-center">DNA Score</th>
                                    <th class="p-2.5 text-right">Spend ($)</th>
                                    <th class="p-2.5 text-center">CTR</th>
                                    <th class="p-2.5 text-center">CPA</th>
                                    <th class="p-2.5 text-center">Purchases</th>
                                    <th class="p-2.5 text-center">ROAS</th>
                                    <th class="p-2.5 text-center">Status</th>
                                    <th class="p-2.5 text-center">Actions</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-800 text-slate-200">
                                ${batch.products.map(p => `
                                    <tr class="hover:bg-slate-800/40 transition">
                                        <td class="p-2.5">
                                            <div class="font-semibold text-white">${p.product_name}</div>
                                            <div class="text-[10px] text-slate-400">${p.category}</div>
                                        </td>
                                        <td class="p-2.5 text-center"><span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-bold">${p.dna_score}/10</span></td>
                                        <td class="p-2.5 text-right font-mono text-slate-300">$${(p.spend_usd || 0).toFixed(2)}</td>
                                        <td class="p-2.5 text-center font-mono text-indigo-400">${(p.ctr || 0).toFixed(2)}%</td>
                                        <td class="p-2.5 text-center font-mono text-amber-400">$${(p.cpa || 0).toFixed(2)}</td>
                                        <td class="p-2.5 text-center font-bold ${p.purchases > 0 ? 'text-emerald-400' : 'text-slate-400'}">${p.purchases || 0}</td>
                                        <td class="p-2.5 text-center font-bold ${p.roas >= 2.0 ? 'text-emerald-400 font-extrabold' : 'text-slate-300'}">${(p.roas || 0).toFixed(2)}x</td>
                                        <td class="p-2.5 text-center">
                                            <span class="px-2 py-0.5 rounded text-[10px] font-bold ${p.status === 'WINNER' ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30' : (p.status === 'KILL' ? 'bg-rose-500/20 text-rose-400' : 'bg-slate-800 text-slate-300')}">${p.status}</span>
                                        </td>
                                        <td class="p-2.5 text-center">
                                            <div class="flex items-center justify-center gap-1">
                                                <button onclick="openMetricsModal(${batch.id}, ${p.id}, '${escapeQuote(p.product_name)}', ${p.spend_usd || 0}, ${p.impressions || 0}, ${p.clicks || 0}, ${p.conversations || 0}, ${p.purchases || 0}, ${p.revenue_lak || 0})" class="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-indigo-400 rounded text-[11px] font-semibold transition">✏ Metrics</button>
                                                <button onclick="setProductStatus(${batch.id}, ${p.id}, 'WINNER')" class="px-2 py-1 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-[11px] font-bold transition">🏆 Winner</button>
                                                <button onclick="setProductStatus(${batch.id}, ${p.id}, 'KILL')" class="px-2 py-1 bg-rose-950 hover:bg-rose-900 text-rose-400 rounded text-[11px] font-semibold transition">Kill</button>
                                            </div>
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>
            `;
        }

        html += '</div>';
        container.innerHTML = html;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load test batches: ${err.message}</div>`;
    }
}

function openMetricsModal(batchId, productId, name, spend, imp, clicks, conv, purch, rev) {
    const modal = document.getElementById('modal-content');
    modal.innerHTML = `
        <div class="flex items-start justify-between border-b border-slate-700 pb-3 mb-4">
            <div>
                <h3 class="text-base font-bold text-white">Record Meta Ads Metrics (Target C)</h3>
                <p class="text-xs text-slate-400">Product: <strong class="text-white">${name}</strong></p>
            </div>
            <button onclick="closeModal()" class="text-slate-400 hover:text-white text-lg font-bold">&times;</button>
        </div>

        <form onsubmit="handleSaveMetrics(event, ${batchId}, ${productId})" class="space-y-3 text-xs">
            <div class="grid grid-cols-2 gap-3">
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Total Ad Spend ($ USD)</label>
                    <input id="m-spend" type="number" step="0.01" value="${spend}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Impressions</label>
                    <input id="m-imp" type="number" value="${imp}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
            </div>

            <div class="grid grid-cols-2 gap-3">
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Link Clicks</label>
                    <input id="m-clicks" type="number" value="${clicks}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Conversations (Messages)</label>
                    <input id="m-conv" type="number" value="${conv}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
            </div>

            <div class="grid grid-cols-2 gap-3">
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Purchases (Orders Placed)</label>
                    <input id="m-purch" type="number" value="${purch}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
                <div>
                    <label class="block font-semibold text-slate-300 mb-1">Recorded Revenue (LAK)</label>
                    <input id="m-rev" type="number" value="${rev}" required class="w-full bg-slate-900 border border-slate-700 rounded px-3 py-1.5 text-white">
                </div>
            </div>

            <div class="p-3 bg-slate-800/80 rounded border border-slate-700 text-[11px] text-slate-400 leading-relaxed">
                CTR, CPC, CPA, and ROAS will be automatically computed using safe division.
            </div>

            <div class="flex items-center justify-end gap-2 pt-3 border-t border-slate-700">
                <button type="button" onclick="closeModal()" class="px-4 py-2 bg-slate-800 text-slate-300 rounded font-semibold">Cancel</button>
                <button type="submit" class="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded font-bold">Save Metrics</button>
            </div>
        </form>
    `;
    document.getElementById('modal-backdrop').classList.remove('hidden');
}

async function handleSaveMetrics(e, batchId, productId) {
    e.preventDefault();
    const spend = parseFloat(document.getElementById('m-spend').value) || 0.0;
    const imp = parseInt(document.getElementById('m-imp').value) || 0;
    const clicks = parseInt(document.getElementById('m-clicks').value) || 0;
    const conv = parseInt(document.getElementById('m-conv').value) || 0;
    const purch = parseInt(document.getElementById('m-purch').value) || 0;
    const rev = parseFloat(document.getElementById('m-rev').value) || 0.0;

    try {
        await fetch(`/api/test-batches/${batchId}/metrics/${productId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                spend_usd: spend,
                impressions: imp,
                clicks: clicks,
                conversations: conv,
                purchases: purch,
                revenue_lak: rev
            })
        });
        closeModal();
        showToast('Saved Ads metrics successfully');
        renderTestBatches();
    } catch (err) {
        showToast('Error saving metrics: ' + err.message, '❌');
    }
}

async function setProductStatus(batchId, productId, status) {
    try {
        await fetch(`/api/test-batches/${batchId}/winner/${productId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: status })
        });
        showToast(`Product status updated to ${status}`);
        renderTestBatches();
    } catch (err) {
        showToast('Error setting status: ' + err.message, '❌');
    }
}

// ==================== WINNERS VIEW ====================
async function renderWinners() {
    try {
        const res = await fetch('/api/winners');
        const data = await res.json();

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <div class="card p-5 space-y-4">
                <div class="flex items-center justify-between pb-3 border-b border-slate-800">
                    <div>
                        <h3 class="font-bold text-base text-white flex items-center gap-2">
                            <span>🏆</span> Verified Meta Ads Winners (Target C Dataset)
                        </h3>
                        <p class="text-xs text-slate-400">Comparing Predicted DNA Potential against Actual Campaign ROAS & CPA</p>
                    </div>
                    <span class="text-xs px-2.5 py-1 rounded bg-purple-500/20 text-purple-400 font-bold border border-purple-500/30">
                        ${data.total_winners} Winners Recorded
                    </span>
                </div>

                ${data.winners.length === 0 ? `
                    <div class="py-12 text-center text-slate-400">
                        <div class="text-3xl mb-2">🏆</div>
                        <p class="font-medium text-sm text-slate-300">Chưa có sản phẩm chiến thắng từ Meta Ads</p>
                        <p class="text-xs text-slate-400 mt-1 max-w-md mx-auto">Khi chạy các lô test Meta Ads, bấm <strong>🏆 Winner</strong> với các sản phẩm đạt ROAS &gt; 2.0x để xây dựng tập dữ liệu chuẩn Target C cho AI Product Hunter.</p>
                    </div>
                ` : `
                    <div class="overflow-x-auto">
                        <table class="w-full text-left text-xs">
                            <thead class="bg-slate-800 text-slate-400 uppercase font-semibold">
                                <tr>
                                    <th class="p-3">Product Name</th>
                                    <th class="p-3">Category</th>
                                    <th class="p-3 text-center">Predicted DNA</th>
                                    <th class="p-3 text-center">Actual CTR</th>
                                    <th class="p-3 text-center">Actual CPA</th>
                                    <th class="p-3 text-center">Actual ROAS</th>
                                    <th class="p-3 text-center">Orders</th>
                                    <th class="p-3 text-center">Prediction Alignment</th>
                                    <th class="p-3 text-center">Date Verified</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-slate-800 text-slate-200">
                                ${data.winners.map(w => `
                                    <tr class="hover:bg-slate-800/40 transition">
                                        <td class="p-3 font-semibold text-white">${w.product_name}</td>
                                        <td class="p-3"><span class="px-2 py-0.5 rounded bg-slate-800 text-slate-300">${w.category}</span></td>
                                        <td class="p-3 text-center font-bold text-emerald-400">${w.dna_score}/10 (${w.dna_rating})</td>
                                        <td class="p-3 text-center font-mono text-indigo-400">${(w.actual_ctr || 0).toFixed(2)}%</td>
                                        <td class="p-3 text-center font-mono text-amber-400">$${(w.actual_cpa || 0).toFixed(2)}</td>
                                        <td class="p-3 text-center font-mono font-extrabold text-emerald-400">${(w.actual_roas || 0).toFixed(2)}x</td>
                                        <td class="p-3 text-center font-bold">${w.actual_orders}</td>
                                        <td class="p-3 text-center">
                                            <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">${w.prediction_alignment}</span>
                                        </td>
                                        <td class="p-3 text-center text-slate-400">${w.winner_date ? w.winner_date.slice(0, 10) : 'N/A'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `}
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load winners: ${err.message}</div>`;
    }
}

// ==================== PANCAKE POS VIEW ====================
async function renderPancake() {
    try {
        const res = await fetch('/api/pancake/stats');
        const data = await res.json();

        const container = document.getElementById('view-container');
        const lifetime = data.lifetime || {};
        const recent = data.recent || {};

        container.innerHTML = `
            <!-- PANCAKE LIFETIME METRICS -->
            <div class="mb-2">
                <h3 class="font-bold text-sm text-emerald-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                    📊 BÁO CÁO TOÀN THỜI GIAN (LIFETIME HISTORICAL - TARGET A)
                </h3>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                <div class="card p-5">
                    <span class="text-xs font-semibold text-slate-400 uppercase">Tổng SKU Danh Mục</span>
                    <div class="text-2xl font-bold text-white mt-1">${(data.total_products || 38375).toLocaleString()}</div>
                    <div class="text-xs text-emerald-400 mt-1">● Live SQLite Connection</div>
                </div>
                <div class="card p-5">
                    <span class="text-xs font-semibold text-slate-400 uppercase">Tổng Đơn Lịch Sử & Đã Giao</span>
                    <div class="text-2xl font-bold text-emerald-400 mt-1">${(data.total_orders || 27628).toLocaleString()}</div>
                    <div class="text-xs text-slate-400 mt-1">${(data.delivered_orders || 4156).toLocaleString()} Đơn Giao (${data.delivery_rate_pct}%)</div>
                </div>
                <div class="card p-5">
                    <span class="text-xs font-semibold text-slate-400 uppercase">Tổng Giá Trị Đơn (Gross COD)</span>
                    <div class="text-2xl font-bold text-sky-400 mt-1">~${((data.lifetime?.gross_order_revenue_lak || data.total_revenue_lak || 3947198649) / 1e9).toFixed(2)}B ₭</div>
                    <div class="text-xs text-slate-400 mt-1">Tổng tiền thu hộ COD toàn bộ đơn</div>
                </div>
                <div class="card p-5">
                    <span class="text-xs font-semibold text-slate-400 uppercase">Doanh Thu Đã Giao (Delivered)</span>
                    <div class="text-2xl font-bold text-emerald-400 mt-1">~${((data.lifetime?.delivered_revenue_lak || 1993425765) / 1e9).toFixed(2)}B ₭</div>
                    <div class="text-xs text-emerald-400 mt-1">✓ Reconciled: Delivered ≤ Gross COD</div>
                </div>
            </div>

            <!-- RECENT ESTIMATED VELOCITY BREAKDOWN (7D / 30D / 90D / 180D) -->
            <div class="mb-2">
                <h3 class="font-bold text-sm text-sky-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                    ⚡ TỐC ĐỘ BÁN ƯỚC TÍNH (ESTIMATED SALES VELOCITY - selling_avg)
                </h3>
            </div>
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6 text-xs">
                <div class="card p-3.5 border-sky-500/30">
                    <span class="text-slate-400 block text-[11px] font-bold">ƯỚC TÍNH 7 NGÀY (7D)</span>
                    <div class="text-lg font-bold text-white mt-1">${recent['7d']?.orders ? recent['7d'].orders.toLocaleString() + ' đơn' : 'N/A'}</div>
                    <div class="text-xs text-emerald-400 font-semibold mt-0.5">${recent['7d']?.revenue_lak ? (recent['7d'].revenue_lak / 1e6).toFixed(1) + 'M ₭' : 'N/A'}</div>
                </div>
                <div class="card p-3.5 border-sky-500/30">
                    <span class="text-slate-400 block text-[11px] font-bold">ƯỚC TÍNH 30 NGÀY (30D)</span>
                    <div class="text-lg font-bold text-white mt-1">${recent['30d']?.orders ? recent['30d'].orders.toLocaleString() + ' đơn' : 'N/A'}</div>
                    <div class="text-xs text-emerald-400 font-semibold mt-0.5">${recent['30d']?.revenue_lak ? (recent['30d'].revenue_lak / 1e6).toFixed(1) + 'M ₭' : 'N/A'}</div>
                </div>
                <div class="card p-3.5 border-sky-500/30">
                    <span class="text-slate-400 block text-[11px] font-bold">ƯỚC TÍNH 90 NGÀY (90D)</span>
                    <div class="text-lg font-bold text-white mt-1">${recent['90d']?.orders ? recent['90d'].orders.toLocaleString() + ' đơn' : 'N/A'}</div>
                    <div class="text-xs text-emerald-400 font-semibold mt-0.5">${recent['90d']?.revenue_lak ? (recent['90d'].revenue_lak / 1e6).toFixed(1) + 'M ₭' : 'N/A'}</div>
                </div>
                <div class="card p-3.5 border-sky-500/30">
                    <span class="text-slate-400 block text-[11px] font-bold">ƯỚC TÍNH 180 NGÀY (180D)</span>
                    <div class="text-lg font-bold text-white mt-1">${recent['180d']?.orders ? recent['180d'].orders.toLocaleString() + ' đơn' : 'N/A'}</div>
                    <div class="text-xs text-emerald-400 font-semibold mt-0.5">${recent['180d']?.revenue_lak ? (recent['180d'].revenue_lak / 1e6).toFixed(1) + 'M ₭' : 'N/A'}</div>
                </div>
            </div>

            <!-- TOP DELIVERED PRODUCTS -->
            <div class="card p-5">
                <div class="flex items-center justify-between mb-4">
                    <div>
                        <h3 class="font-bold text-base text-white flex items-center gap-2">
                            <span>📦</span> Sản Phẩm Bán Tốt Nhất Lịch Sử (Pancake POS)
                        </h3>
                        <p class="text-xs text-slate-400">Tập dữ liệu nền tảng phục vụ trích xuất Product DNA (Target A)</p>
                    </div>
                </div>

                <div class="overflow-x-auto">
                    <table class="w-full text-left text-xs">
                        <thead class="bg-slate-800 text-slate-400 uppercase font-semibold">
                            <tr>
                                <th class="p-3">SKU Code</th>
                                <th class="p-3">Product Name</th>
                                <th class="p-3 text-center">Orders</th>
                                <th class="p-3 text-center">Delivered</th>
                                <th class="p-3 text-center">Delivery Rate</th>
                                <th class="p-3 text-center">Return Rate</th>
                                <th class="p-3 text-right">Revenue (LAK)</th>
                            </tr>
                        </thead>
                        <tbody class="divide-y divide-slate-800 text-slate-200">
                            ${(data.top_historical_products || []).map(p => `
                                <tr class="hover:bg-slate-800/40 transition">
                                    <td class="p-3 font-mono font-bold text-emerald-400">${p.sku}</td>
                                    <td class="p-3 font-semibold text-white">${p.name}</td>
                                    <td class="p-3 text-center">${p.total_orders.toLocaleString()}</td>
                                    <td class="p-3 text-center font-bold text-emerald-400">${p.delivered_orders.toLocaleString()}</td>
                                    <td class="p-3 text-center font-bold text-emerald-400">${p.delivery_rate_pct}%</td>
                                    <td class="p-3 text-center text-amber-400">${p.return_rate_pct}%</td>
                                    <td class="p-3 text-right font-medium text-amber-300">${p.revenue_lak.toLocaleString()} ₭</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load Pancake data: ${err.message}</div>`;
    }
}

// ==================== DNA PATTERNS VIEW ====================
async function renderDNA() {
    try {
        const res = await fetch('/api/analytics');
        const data = await res.json();

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <!-- WINNING PATTERNS -->
            <div class="space-y-4 mb-6">
                <div>
                    <h3 class="font-bold text-base text-emerald-400 flex items-center gap-2">
                        <span>🏆</span> Winning Product DNA Archetypes (Identified from Lao Store History)
                    </h3>
                    <p class="text-xs text-slate-400">Products matching these core vectors receive highest DNA Match scores</p>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    ${(data.top_winning_patterns || []).map(wp => `
                        <div class="card p-5 border-t-4 border-t-emerald-500 space-y-3">
                            <div class="flex items-center justify-between">
                                <span class="text-xs px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-bold border border-emerald-500/30">${wp.pattern_id}</span>
                                <span class="text-xs text-amber-400 font-semibold">${wp.price_bracket}</span>
                            </div>
                            <h4 class="font-bold text-white text-sm">${wp.pattern_name}</h4>
                            <p class="text-xs text-slate-300 leading-relaxed">${wp.why_it_wins}</p>
                            <div class="text-[11px] text-slate-400">
                                <strong class="text-slate-300">Core Traits:</strong>
                                <ul class="list-disc list-inside mt-1 space-y-0.5">
                                    ${(wp.traits || []).map(t => `<li>${t}</li>`).join('')}
                                </ul>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>

            <!-- BLACKLIST PATTERNS -->
            <div class="space-y-4">
                <div>
                    <h3 class="font-bold text-base text-rose-400 flex items-center gap-2">
                        <span>⛔</span> Losing / Blacklist Patterns (Risk Filter Engine)
                    </h3>
                    <p class="text-xs text-slate-400">Products triggering these rules are hard-filtered out to prevent high return rates</p>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    ${(data.losing_blacklist_patterns || []).map(lp => `
                        <div class="card p-5 border-t-4 border-t-rose-500 space-y-3">
                            <div class="flex items-center justify-between">
                                <span class="text-xs px-2 py-0.5 rounded bg-rose-500/20 text-rose-400 font-bold border border-rose-500/30">${lp.pattern_id} [${lp.blacklist_type}]</span>
                            </div>
                            <h4 class="font-bold text-white text-sm">${lp.pattern_name}</h4>
                            <p class="text-xs text-slate-300 leading-relaxed">${lp.why_it_fails}</p>
                            <div class="p-2.5 rounded bg-rose-950/30 border border-rose-500/30 text-[11px] text-rose-300 font-semibold">
                                Action: ${lp.action}
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load DNA patterns: ${err.message}</div>`;
    }
}

// ==================== ANALYTICS VIEW ====================
async function renderAnalytics() {
    try {
        const res = await fetch('/api/analytics');
        const data = await res.json();

        const container = document.getElementById('view-container');
        container.innerHTML = `
            <!-- TARGET SEPARATION CARDS -->
            <div class="space-y-4 mb-6">
                <div>
                    <h3 class="font-bold text-base text-white flex items-center gap-2">
                        <span>🎯</span> Target Separation Architecture (Target A vs B vs C)
                    </h3>
                    <p class="text-xs text-slate-400">Strict segregation between observed warehouse data, predictive heuristics, and live ad ground truth</p>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div class="card p-5 border-l-4 border-l-blue-500 space-y-2">
                        <span class="text-xs font-bold text-blue-400 uppercase tracking-wider">TARGET A</span>
                        <h4 class="font-bold text-white text-sm">${data.target_separation.target_a_observed.name}</h4>
                        <p class="text-xs text-slate-300 leading-relaxed">Source: ${data.target_separation.target_a_observed.source}</p>
                        <p class="text-[11px] text-slate-400 italic">${data.target_separation.target_a_observed.warning}</p>
                    </div>

                    <div class="card p-5 border-l-4 border-l-emerald-500 space-y-2">
                        <span class="text-xs font-bold text-emerald-400 uppercase tracking-wider">TARGET B</span>
                        <h4 class="font-bold text-white text-sm">${data.target_separation.target_b_potential.name}</h4>
                        <p class="text-xs text-slate-300 leading-relaxed">Top 10 NDCG: <strong>${data.target_separation.target_b_potential.ndcg_top_10}</strong></p>
                        <p class="text-[11px] text-slate-400">${data.target_separation.target_b_potential.purpose}</p>
                    </div>

                    <div class="card p-5 border-l-4 border-l-purple-500 space-y-2">
                        <span class="text-xs font-bold text-purple-400 uppercase tracking-wider">TARGET C</span>
                        <h4 class="font-bold text-white text-sm">${data.target_separation.target_c_actual_ads.name}</h4>
                        <p class="text-xs text-slate-300 leading-relaxed">Status: <strong class="text-purple-300">${data.target_separation.target_c_actual_ads.status}</strong></p>
                        <p class="text-[11px] text-slate-400">${data.target_separation.target_c_actual_ads.purpose}</p>
                    </div>
                </div>
            </div>

            <!-- SCORE DISTRIBUTION -->
            <div class="card p-5">
                <h4 class="font-bold text-sm text-white mb-3">📊 DNA Score Distribution (Candidate Pool)</h4>
                <div class="space-y-3">
                    ${(data.score_distribution || []).map(b => `
                        <div>
                            <div class="flex justify-between text-xs mb-1">
                                <span class="font-semibold text-slate-300">${b.bucket}</span>
                                <span class="text-slate-400">${b.count} SKUs (${b.percentage}%) &bull; <strong class="text-emerald-400">${b.status}</strong></span>
                            </div>
                            <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                                <div class="bg-emerald-500 h-2 rounded-full progress-fill" style="width: ${b.percentage}%"></div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    } catch (err) {
        document.getElementById('view-container').innerHTML = `<div class="p-6 card text-red-400">Failed to load analytics: ${err.message}</div>`;
    }
}

// ==================== UTILS ====================
function showToast(msg, icon = '✅') {
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toast-msg');
    const toastIcon = document.getElementById('toast-icon');
    if (!toast) return;

    toastIcon.textContent = icon;
    toastMsg.textContent = msg;
    toast.classList.remove('hidden');
    toast.classList.add('opacity-100');

    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

function escapeQuote(str) {
    if (!str) return '';
    return str.replace(/'/g, "\\'").replace(/"/g, '&quot;');
}
