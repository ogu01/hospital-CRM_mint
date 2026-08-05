let selectedHospitalId = null;
let currentMode = 'user';
let tableColumns = [];

// 통계 프로그램(별도 프로젝트: mint_his_stats)이 떠 있는 주소.
const STATS_APP_URL = 'http://localhost:8010';

function openStats() {
    if (!selectedHospitalId) return;
    const params = new URLSearchParams({
        hospital_code: selectedHospitalId,
        stat_type: 'consultation',
        period_type: 'monthly',
    });
    window.open(`${STATS_APP_URL}/?${params}`, '_blank');
}

const config = {
    'user': {
        api: '/api/users',
        title: '👥 상담사 계정 관리',
        pk: 'AGID',
        defaultCols: ['AGID', 'AGPW', 'AGNM', 'DPCD', 'USFL'],
        numericFields: []
    },
    'type': {
        api: '/api/types',
        title: '📂 상담유형 관리',
        pk: 'IDX',
        defaultCols: ['IDX', 'STAT1', 'STAT2', 'SORT1', 'SORT2', 'NEWPT'],
        numericFields: ['sort1', 'sort2', 'newpt', 'idx']
    },
    'tscd': {
        api: '/api/tscd',
        title: '🚦 TSCD 상태코드 관리',
        pk: 'TSCD',
        defaultCols: ['TTCD', 'TSCD', 'TSNM', 'SORT'],
        numericFields: ['sort']
    }
};

window.onload = () => { fetchHospitals(); };

async function fetchHospitals(keyword = '') {
    try {
        const url = keyword ? `/api/hospitals/?keyword=${encodeURIComponent(keyword)}` : '/api/hospitals/';
        const response = await fetch(url);
        const hospitals = await response.json();
        const ul = document.getElementById('hospitalList');
        ul.innerHTML = "";
        hospitals.forEach(h => {
            const li = document.createElement("li");
            li.innerHTML = `<small style="color:#4f46e5; font-weight:bold;">${h.HOCD}</small> <span style="margin-left:10px;">${h.HONM}</span>`;
            li.onclick = (e) => selectHospital(h, e);
            ul.appendChild(li);
        });
    } catch (error) { console.error("병원 로드 실패", error); }
}

function filterHospitals() {
    fetchHospitals(document.getElementById('searchInput').value);
}

function selectHospital(hospital, event) {
    selectedHospitalId = hospital.HOCD;
    hideAll();
    document.getElementById('empty-state').classList.add('hidden');
    document.querySelectorAll('#hospitalList li').forEach(li => li.classList.remove('active'));
    event.currentTarget.classList.add('active');
    document.getElementById('mode-select').classList.remove('hidden');
    document.getElementById('selectedHospitalName').innerText = hospital.HONM;
    document.getElementById('selectedHospitalInfo').innerText = `병원코드: ${hospital.HOCD}`;
}

async function showManagement(mode) {
    currentMode = mode;
    document.getElementById('management-tools').classList.remove('hidden');
    document.getElementById('table-title').innerText = config[mode].title;

    const excelBtn = document.getElementById('excelBtnLabel');
    if(mode === 'tscd') excelBtn.classList.add('hidden');
    else excelBtn.classList.remove('hidden');

    await loadTableData();
}

async function loadTableData() {
    if (!selectedHospitalId) return;
    const currentConf = config[currentMode];
    document.getElementById('user-list-card').classList.remove('hidden');

    try {
        const response = await fetch(`${currentConf.api}/list/${selectedHospitalId}`);
        const data = await response.json();
        const theadTr = document.getElementById('dynamic-thead');
        const tbody = document.getElementById('userListBody');

        theadTr.innerHTML = "";
        tbody.innerHTML = "";

        if (data.length === 0) {
            tableColumns = currentConf.defaultCols;
        } else {
            tableColumns = Object.keys(data[0]);
        }

        tableColumns.forEach(col => {
            const th = document.createElement("th");
            th.innerText = col.toUpperCase();
            theadTr.appendChild(th);
        });
        const actionTh = document.createElement("th");
        actionTh.innerText = "관리";
        actionTh.style.width = "120px";
        theadTr.appendChild(actionTh);

        data.forEach(item => {
            const tr = document.createElement("tr");
            const pkKey = currentConf.pk;
            const pkValue = (item[pkKey] || item[pkKey.toLowerCase()] || "").toString();

            tableColumns.forEach(col => {
                const td = document.createElement("td");
                td.innerText = item[col] !== null ? item[col] : "";
                td.setAttribute("data-key", col);
                tr.appendChild(td);
            });

            tr.ondblclick = () => enableRowEdit(tr, pkValue);

            const btnTd = document.createElement("td");
            btnTd.innerHTML = `<button class="btn btn-danger" style="padding:4px 8px;" onclick="deleteItem('${pkValue}')">삭제</button>`;
            tr.appendChild(btnTd);
            tbody.appendChild(tr);
        });
    } catch (error) { alert("데이터 로드 중 오류가 발생했습니다."); }
}

function goCreate() {
    const tbody = document.getElementById('userListBody');
    if (document.querySelector('.new-row')) return;

    const tr = document.createElement("tr");
    tr.className = "new-row";

    tableColumns.forEach(col => {
        const td = document.createElement("td");
        td.setAttribute("data-key", col);
        if (col.toUpperCase() === 'IDX') {
            td.innerHTML = `<span style="color:#aaa; font-size:0.8em;">(자동생성)</span>`;
        } else {
            td.innerHTML = `<input type="text" class="edit-input" placeholder="${col}">`;
        }
        tr.appendChild(td);
    });

    const btnTd = document.createElement("td");
    btnTd.innerHTML = `
        <button class="btn btn-success" style="padding:4px 8px;" onclick="saveNewItem(this.parentElement.parentElement)">등록</button>
        <button class="btn btn-outline" style="padding:4px 8px;" onclick="this.parentElement.parentElement.remove()">취소</button>
    `;
    tr.appendChild(btnTd);
    tbody.prepend(tr);
}

async function saveNewItem(tr) {
    const payload = {};
    const currentConf = config[currentMode];

    tr.querySelectorAll('td[data-key]').forEach(td => {
        const key = td.getAttribute("data-key").toLowerCase();
        const input = td.querySelector('input');

        if (key === 'idx') return;

        if (input) {
            let val = input.value.trim();
            if (currentConf.numericFields.includes(key)) {
                payload[key] = val ? parseInt(val) : 0;
            } else {
                payload[key] = val;
            }
        }
    });

    try {
        const response = await fetch(`${currentConf.api}/register/${selectedHospitalId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            alert("✅ 등록 완료");
            await loadTableData();
        } else {
            const errorRes = await response.json().catch(() => ({}));
            alert(`❌ 등록 실패: ${errorRes.detail?.[0]?.msg || "형식을 확인하세요."}`);
        }
    } catch (error) { alert("🚨 통신 에러"); }
}

function enableRowEdit(tr, pkValue) {
    if (tr.classList.contains('editing-row')) return;
    tr.classList.add('editing-row');

    tr.querySelectorAll('td[data-key]').forEach(td => {
        const key = td.getAttribute("data-key").toUpperCase();
        const value = td.innerText.trim();

        // [포인트 1] IDX(자동생성)를 제외한 모든 PK(AGID, TTCD, TSCD 등) 컬럼을 input 수정창으로 전면 개방!
        if (key === 'IDX') { // ◀ 수정: 자동 증가값인 IDX만 잠금 유지
            td.innerHTML = `<b style="color:#666;">${value}</b>`;
        } else {
            td.innerHTML = `<input type="text" class="edit-input" value="${value}">`; // ◀ 수정: 다른 PK 필드들은 이제 마음대로 수정 가능
        }
    });

    const btnTd = tr.lastElementChild;
    btnTd.innerHTML = `
        <button class="btn btn-success" style="padding:4px 8px;" onclick="saveRowEdit(this.parentElement.parentElement, '${pkValue}')">저장</button>
        <button class="btn btn-outline" style="padding:4px 8px;" onclick="loadTableData()">취소</button>
    `;
}

async function saveRowEdit(tr, pkValue) {
    const payload = {};
    const currentConf = config[currentMode];

    // 모든 셀의 데이터 일괄 수집
    tr.querySelectorAll('td[data-key]').forEach(td => {
        const key = td.getAttribute("data-key").toUpperCase();
        if (key === 'IDX') return;
        const input = td.querySelector('.edit-input');

        let val = input ? input.value.trim() : td.innerText.trim();

        const upperNumericFields = currentConf.numericFields.map(f => f.toUpperCase());

        if (upperNumericFields.includes(key) || key === 'IDX') {
            payload[key] = val !== "" ? Number(val) : 0;
        } else {
            payload[key] = val;
        }
    });

    // [포인트 2] 원본 데이터 조회용 주소(Target API URL) 매핑 보정
    let targetApiUrl = "";

    if (currentMode === 'tscd') {
        const parts = pkValue.split('|');
        const originTtcd = parts[0];
        const originTscd = parts[1];
        targetApiUrl = `${currentConf.api}/update/${originTscd}?hospital_id=${selectedHospitalId}`;
    } else {
        targetApiUrl = `${currentConf.api}/update/${pkValue}?hospital_id=${selectedHospitalId}`;
    }

    // 🔍 [디버그 1] 서버로 날아가기 직전 최종 스냅샷 확인
    console.group(`🎯 [디버그] ${currentMode.toUpperCase()} 모드 실행 상태`);
    console.log("1. 인자로 넘어온 pkValue (주소창의 ID가 될 값):", pkValue);
    console.log("2. 최종 조립된 서버 주소 (targetApiUrl):", targetApiUrl);
    console.log("3. 바디에 실려 나가는 데이터 (payload):", payload);
    console.groupEnd();

    try {
        const response = await fetch(targetApiUrl, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        if (response.ok) {
            alert("✅ 수정 성공!");
            await loadTableData();
        } else {
            const errorText = await response.text();

            // 🔍 [디버그 2] 서버가 실패(500)했을 때 백엔드가 보내준 에러 메시지 상세 출력
            console.error("🚨 [디버그] 서버가 응답한 리얼 에러 텍스트:", errorText);

            alert(`❌ 수정 실패: ${errorText || "서버 응답 오류가 발생했습니다."}`);
        }
    } catch (error) {
        console.error("통신 장애:", error);
        alert("🚨 서버와 연결할 수 없습니다.");
    }
}

async function deleteItem(pkValue) {
    if (!confirm(`정말로 삭제하시겠습니까?`)) return;
    const currentConf = config[currentMode];
    try {
        const response = await fetch(`${currentConf.api}/delete/${selectedHospitalId}/${pkValue}`, { method: "DELETE" });
        if (response.ok) { alert("삭제 완료"); await loadTableData(); }
        else { alert("삭제 실패"); }
    } catch (error) { alert("통신 에러"); }
}

async function uploadExcel() {
    const fileInput = document.getElementById('excelFile');
    const file = fileInput.files[0];
    if (!file) return;
    if (!confirm(`'${file.name}' 파일을 업로드하시겠습니까?`)) { fileInput.value = ''; return; }

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch(`${config[currentMode].api}/import-excel/${selectedHospitalId}`, {
            method: "POST",
            body: formData
        });
        if (response.ok) { alert("✅ 업로드 완료"); await loadTableData(); }
        else { alert("❌ 업로드 실패"); }
    } catch (error) { alert("서버 통신 오류"); }
    finally { fileInput.value = ''; }
}

function backToMenu() {
    document.getElementById('management-tools').classList.add('hidden');
    document.getElementById('user-list-card').classList.add('hidden');
}
function hideAll() {
    document.getElementById('mode-select').classList.add('hidden');
    document.getElementById('management-tools').classList.add('hidden');
    document.getElementById('user-list-card').classList.add('hidden');
}
function cancelUserList() { document.getElementById('user-list-card').classList.add('hidden'); }
