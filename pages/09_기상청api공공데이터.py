

import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# ==========================================
# 1. 기본 설정
# ==========================================

st.set_page_config(
    page_title="오늘의 날씨",
    page_icon="☁️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")
API_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0/getVilageFcst"
)

# ==========================================
# 2. 지역 데이터
# 위도, 경도 (각 지역의 대표 지점)
# ==========================================

REGIONS = {
    "서울특별시": {
        "종로구": (37.5729, 126.9794),
        "중구": (37.5636, 126.9976),
        "용산구": (37.5326, 126.9900),
        "성동구": (37.5635, 127.0368),
        "광진구": (37.5385, 127.0823),
        "동대문구": (37.5744, 127.0396),
        "중랑구": (37.6063, 127.0927),
        "성북구": (37.5894, 127.0167),
        "강북구": (37.6396, 127.0257),
        "도봉구": (37.6688, 127.0471),
        "노원구": (37.6542, 127.0568),
        "은평구": (37.6027, 126.9291),
        "서대문구": (37.5791, 126.9368),
        "마포구": (37.5663, 126.9014),
        "양천구": (37.5169, 126.8664),
        "강서구": (37.5509, 126.8495),
        "구로구": (37.4954, 126.8874),
        "금천구": (37.4569, 126.8955),
        "영등포구": (37.5264, 126.8963),
        "동작구": (37.5124, 126.9393),
        "관악구": (37.4784, 126.9516),
        "서초구": (37.4837, 127.0324),
        "강남구": (37.5172, 127.0473),
        "송파구": (37.5145, 127.1059),
        "강동구": (37.5301, 127.1238)
    },

    "부산광역시": {
        "중구": (35.1062, 129.0323),
        "서구": (35.0979, 129.0244),
        "동구": (35.1293, 129.0455),
        "영도구": (35.0912, 129.0679),
        "부산진구": (35.1629, 129.0532),
        "동래구": (35.2049, 129.0837),
        "남구": (35.1366, 129.0842),
        "북구": (35.1972, 128.9903),
        "해운대구": (35.1631, 129.1635),
        "사하구": (35.1046, 128.9748),
        "금정구": (35.2429, 129.0921),
        "강서구": (35.2122, 128.9806),
        "연제구": (35.1762, 129.0798),
        "수영구": (35.1456, 129.1131),
        "사상구": (35.1526, 128.9913),
        "기장군": (35.2445, 129.2223)
    },

    "인천광역시": {
        "중구": (37.4738, 126.6216),
        "동구": (37.4738, 126.6432),
        "미추홀구": (37.4637, 126.6500),
        "연수구": (37.4102, 126.6783),
        "남동구": (37.4473, 126.7314),
        "부평구": (37.5070, 126.7219),
        "계양구": (37.5374, 126.7377),
        "서구": (37.5454, 126.6759),
        "강화군": (37.7469, 126.4878),
        "옹진군": (37.4465, 126.6368)
    },

    "대구광역시": {
        "중구": (35.8694, 128.6062),
        "동구": (35.8867, 128.6355),
        "서구": (35.8718, 128.5592),
        "남구": (35.8461, 128.5975),
        "북구": (35.8858, 128.5829),
        "수성구": (35.8582, 128.6308),
        "달서구": (35.8299, 128.5327),
        "달성군": (35.7747, 128.4314),
        "군위군": (36.2428, 128.5727)
    },

    "광주광역시": {
        "동구": (35.1460, 126.9231),
        "서구": (35.1520, 126.8895),
        "남구": (35.1330, 126.9025),
        "북구": (35.1740, 126.9120),
        "광산구": (35.1395, 126.7937)
    },

    "대전광역시": {
        "동구": (36.3120, 127.4548),
        "중구": (36.3250, 127.4214),
        "서구": (36.3554, 127.3833),
        "유성구": (36.3622, 127.3561),
        "대덕구": (36.3467, 127.4155)
    },

    "울산광역시": {
        "중구": (35.5695, 129.3320),
        "남구": (35.5438, 129.3300),
        "동구": (35.5049, 129.4167),
        "북구": (35.5827, 129.3613),
        "울주군": (35.5221, 129.2422)
    },

    "세종특별자치시": {
        "세종시": (36.4800, 127.2890)
    },

    "경기도": {
        "수원시": (37.2636, 127.0286),
        "성남시": (37.4200, 127.1265),
        "의정부시": (37.7381, 127.0337),
        "안양시": (37.3943, 126.9568),
        "부천시": (37.5034, 126.7660),
        "광명시": (37.4786, 126.8644),
        "평택시": (36.9921, 127.1129),
        "동두천시": (37.9035, 127.0606),
        "안산시": (37.3219, 126.8309),
        "고양시": (37.6584, 126.8320),
        "과천시": (37.4292, 126.9876),
        "구리시": (37.5943, 127.1296),
        "남양주시": (37.6360, 127.2165),
        "오산시": (37.1499, 127.0775),
        "시흥시": (37.3800, 126.8029),
        "군포시": (37.3616, 126.9352),
        "의왕시": (37.3449, 126.9683),
        "하남시": (37.5393, 127.2148),
        "용인시": (37.2411, 127.1776),
        "파주시": (37.7599, 126.7800),
        "이천시": (37.2720, 127.4350),
        "안성시": (37.0080, 127.2797),
        "김포시": (37.6153, 126.7156),
        "화성시": (37.1995, 126.8312),
        "광주시": (37.4294, 127.2551),
        "양주시": (37.7853, 127.0458),
        "포천시": (37.8949, 127.2003),
        "여주시": (37.2983, 127.6375),
        "연천군": (38.0964, 127.0748),
        "가평군": (37.8315, 127.5095),
        "양평군": (37.4917, 127.4875)
    },

    "강원특별자치도": {
        "춘천시": (37.8813, 127.7298),
        "원주시": (37.3422, 127.9202),
        "강릉시": (37.7519, 128.8761),
        "동해시": (37.5247, 129.1143),
        "태백시": (37.1641, 128.9856),
        "속초시": (38.2070, 128.5918),
        "삼척시": (37.4499, 129.1656),
        "홍천군": (37.6972, 127.8885),
        "횡성군": (37.4917, 127.9848),
        "영월군": (37.1836, 128.4618),
        "평창군": (37.3707, 128.3903),
        "정선군": (37.3808, 128.6609),
        "철원군": (38.1469, 127.3133),
        "화천군": (38.1062, 127.7082),
        "양구군": (38.1099, 127.9892),
        "인제군": (38.0695, 128.1706),
        "고성군": (38.3806, 128.4679),
        "양양군": (38.0754, 128.6190)
    },

    "충청북도": {
        "청주시": (36.6424, 127.4890),
        "충주시": (36.9910, 127.9259),
        "제천시": (37.1326, 128.1910),
        "보은군": (36.4895, 127.7295),
        "옥천군": (36.3064, 127.5714),
        "영동군": (36.1750, 127.7834),
        "증평군": (36.7850, 127.5815),
        "진천군": (36.8554, 127.4357),
        "괴산군": (36.8153, 127.7866),
        "음성군": (36.9402, 127.6905),
        "단양군": (36.9845, 128.3655)
    },

    "충청남도": {
        "천안시": (36.8151, 127.1139),
        "공주시": (36.4465, 127.1190),
        "보령시": (36.3335, 126.6129),
        "아산시": (36.7898, 127.0025),
        "서산시": (36.7849, 126.4503),
        "논산시": (36.1871, 127.0987),
        "계룡시": (36.2746, 127.2487),
        "당진시": (36.8898, 126.6459),
        "금산군": (36.1088, 127.4882),
        "부여군": (36.2757, 126.9098),
        "서천군": (36.0803, 126.6917),
        "청양군": (36.4591, 126.8023),
        "홍성군": (36.6012, 126.6608),
        "예산군": (36.6821, 126.8489),
        "태안군": (36.7456, 126.2980)
    },

    "전북특별자치도": {
        "전주시": (35.8242, 127.1480),
        "군산시": (35.9676, 126.7369),
        "익산시": (35.9483, 126.9577),
        "정읍시": (35.5699, 126.8560),
        "남원시": (35.4164, 127.3904),
        "김제시": (35.8036, 126.8809),
        "완주군": (35.9046, 127.1620),
        "진안군": (35.7917, 127.4249),
        "무주군": (36.0070, 127.6608),
        "장수군": (35.6473, 127.5210),
        "임실군": (35.6178, 127.2890),
        "순창군": (35.3744, 127.1375),
        "고창군": (35.4358, 126.7020),
        "부안군": (35.7318, 126.7332)
    },

    "전라남도": {
        "목포시": (34.8118, 126.3922),
        "여수시": (34.7604, 127.6622),
        "순천시": (34.9506, 127.4872),
        "나주시": (35.0159, 126.7108),
        "광양시": (34.9407, 127.6959),
        "담양군": (35.3212, 126.9882),
        "곡성군": (35.2820, 127.2919),
        "구례군": (35.2025, 127.4627),
        "고흥군": (34.6113, 127.2756),
        "보성군": (34.7715, 127.0801),
        "화순군": (35.0645, 126.9865),
        "장흥군": (34.6818, 126.9070),
        "강진군": (34.6420, 126.7672),
        "해남군": (34.5736, 126.5990),
        "영암군": (34.8002, 126.6968),
        "무안군": (34.9905, 126.4817),
        "함평군": (35.0659, 126.5166),
        "영광군": (35.2772, 126.5120),
        "장성군": (35.3019, 126.7848),
        "완도군": (34.3110, 126.7550),
        "진도군": (34.4868, 126.2635),
        "신안군": (34.8275, 126.1070)
    },

    "경상북도": {
        "포항시": (36.0190, 129.3435),
        "경주시": (35.8562, 129.2247),
        "김천시": (36.1398, 128.1136),
        "안동시": (36.5684, 128.7294),
        "구미시": (36.1195, 128.3446),
        "영주시": (36.8057, 128.6240),
        "영천시": (35.9733, 128.9386),
        "상주시": (36.4109, 128.1591),
        "문경시": (36.5865, 128.1868),
        "경산시": (35.8251, 128.7415),
        "의성군": (36.3527, 128.6970),
        "청송군": (36.4363, 129.0570),
        "영양군": (36.6667, 129.1125),
        "영덕군": (36.4150, 129.3657),
        "청도군": (35.6474, 128.7362),
        "고령군": (35.7295, 128.2628),
        "성주군": (35.9190, 128.2829),
        "칠곡군": (35.9956, 128.4017),
        "예천군": (36.6469, 128.4370),
        "봉화군": (36.8931, 128.7325),
        "울진군": (36.9931, 129.4004),
        "울릉군": (37.4845, 130.9057)
    },

    "경상남도": {
        "창원시": (35.2281, 128.6811),
        "진주시": (35.1798, 128.1076),
        "통영시": (34.8544, 128.4331),
        "사천시": (35.0038, 128.0642),
        "김해시": (35.2285, 128.8894),
        "밀양시": (35.5038, 128.7464),
        "거제시": (34.8806, 128.6211),
        "양산시": (35.3350, 129.0372),
        "의령군": (35.3222, 128.2617),
        "함안군": (35.2727, 128.4066),
        "창녕군": (35.5446, 128.4923),
        "고성군": (34.9731, 128.3223),
        "남해군": (34.8375, 127.8925),
        "하동군": (35.0672, 127.7513),
        "산청군": (35.4155, 127.8735),
        "함양군": (35.5205, 127.7252),
        "거창군": (35.6867, 127.9095),
        "합천군": (35.5667, 128.1658)
    },

    "제주특별자치도": {
        "제주시": (33.4996, 126.5312),
        "서귀포시": (33.2541, 126.5601)
    }
}

# ==========================================
# 3. 위도, 경도를 기상청 격자 좌표로 변환
# ==========================================

def convert_to_grid(lat, lon):
    RE = 6371.00877
    GRID = 5.0
    SLAT1 = 30.0
    SLAT2 = 60.0
    OLON = 126.0
    OLAT = 38.0
    XO = 43
    YO = 136

    DEGRAD = math.pi / 180.0

    re = RE / GRID
    slat1 = SLAT1 * DEGRAD
    slat2 = SLAT2 * DEGRAD
    olon = OLON * DEGRAD
    olat = OLAT * DEGRAD

    sn = math.log(
        math.cos(slat1) / math.cos(slat2)
    ) / math.log(
        math.tan(math.pi / 4 + slat2 / 2)
        / math.tan(math.pi / 4 + slat1 / 2)
    )

    sf = (
        math.tan(math.pi / 4 + slat1 / 2) ** sn
        * math.cos(slat1)
        / sn
    )

    ro = (
        re * sf
        / math.tan(math.pi / 4 + olat / 2) ** sn
    )

    ra = (
        re * sf
        / math.tan(math.pi / 4 + lat * DEGRAD / 2) ** sn
    )

    theta = lon * DEGRAD - olon

    if theta > math.pi:
        theta -= 2 * math.pi
    if theta < -math.pi:
        theta += 2 * math.pi

    theta *= sn

    nx = int(ra * math.sin(theta) + XO + 0.5)
    ny = int(ro - ra * math.cos(theta) + YO + 0.5)

    return nx, ny


# ==========================================
# 4. API 기준시간 계산
# ==========================================

def get_base_times():
    now = datetime.now(KST) - timedelta(minutes=10)

    base_hours = [2, 5, 8, 11, 14, 17, 20, 23]

    candidates = []

    for day_offset in range(2):
        target_date = now.date() - timedelta(days=day_offset)

        for hour in base_hours:
            candidate = datetime(
                target_date.year,
                target_date.month,
                target_date.day,
                hour,
                0,
                tzinfo=KST
            )

            if candidate <= now:
                candidates.append(candidate)

    return sorted(candidates, reverse=True)


# ==========================================
# 5. 기상청 단기예보 API 요청
# ==========================================

@st.cache_data(ttl=600, show_spinner=False)
def fetch_weather(nx, ny, api_key):

    base_times = get_base_times()
    last_error = None

    for base in base_times[:6]:

        params = {
            "serviceKey": unquote(api_key),
            "pageNo": 1,
            "numOfRows": 1000,
            "dataType": "JSON",
            "base_date": base.strftime("%Y%m%d"),
            "base_time": base.strftime("%H00"),
            "nx": nx,
            "ny": ny
        }

        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=20
            )

            response.raise_for_status()

            data = response.json()

            header = data.get(
                "response", {}
            ).get("header", {})

            result_code = header.get("resultCode")

            if result_code != "00":
                last_error = header.get("resultMsg")
                continue

            body = data["response"]["body"]
            items = body["items"]["item"]

            if isinstance(items, dict):
                items = [items]

            if items:
                return items, base.strftime("%Y-%m-%d %H:%M")

        except requests.exceptions.RequestException as e:
            last_error = str(e)

        except (ValueError, KeyError, TypeError) as e:
            last_error = str(e)

    raise Exception(
        f"날씨 데이터를 가져오지 못했습니다. {last_error}"
    )


# ==========================================
# 6. 날씨 데이터 정리
# ==========================================

def make_weather_table(items):

    df = pd.DataFrame(items)

    if df.empty:
        raise ValueError("예보 데이터가 없습니다.")

    df["fcstDate"] = pd.to_datetime(
        df["fcstDate"], format="%Y%m%d"
    )

    df["fcstTime"] = df["fcstTime"].astype(str)

    df["fcstTime"] = df["fcstTime"].str.zfill(4)

    df["fcstValue"] = df["fcstValue"].astype(str)

    df = df.pivot_table(
        index=["fcstDate", "fcstTime"],
        columns="category",
        values="fcstValue",
        aggfunc="first"
    ).reset_index()

    return df


# ==========================================
# 7. 날씨 상태 및 아이콘
# ==========================================

def get_weather_info(row):

    pty = str(row.get("PTY", "0"))
    sky = str(row.get("SKY", "1"))

    precipitation = {
        "1": ("비", "🌧️"),
        "2": ("비/눈", "🌨️"),
        "3": ("눈", "❄️"),
        "4": ("소나기", "🌦️"),
        "5": ("빗방울", "🌦️"),
        "6": ("빗방울/눈날림", "🌨️"),
        "7": ("눈날림", "🌨️")
    }

    sky_info = {
        "1": ("맑음", "☀️"),
        "3": ("구름 많음", "⛅"),
        "4": ("흐림", "☁️")
    }

    if pty in precipitation:
        return precipitation[pty]

    return sky_info.get(sky, ("정보 없음", "🌤️"))


def get_number(row, category):

    value = row.get(category, None)

    if value is None or pd.isna(value):
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def get_period_data(df, target_date, target_hour):

    day_df = df[df["fcstDate"] == pd.Timestamp(target_date)]

    if day_df.empty:
        return None

    day_df = day_df.copy()

    day_df["hour"] = day_df["fcstTime"].str[:2].astype(int)

    day_df["difference"] = abs(
        day_df["hour"] - target_hour
    )

    row = day_df.sort_values("difference").iloc[0]

    return row


# ==========================================
# 8. 화면 디자인
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F1F8FF;
}

h1, h2, h3 {
    color: #254B70;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #28577D;
}

.sub-title {
    font-size: 15px;
    color: #7794AC;
}

.weather-hero {
    background: linear-gradient(
        135deg, #D9EDFF, #FFFFFF
    );
    padding: 30px;
    border-radius: 24px;
    border: 1px solid #D9EAF8;
    text-align: center;
    margin-bottom: 20px;
}

.hero-temp {
    font-size: 64px;
    font-weight: 800;
    color: #28577D;
}

.hero-weather {
    font-size: 23px;
    color: #527C9D;
}

.day-card {
    background: white;
    border: 1px solid #DDECF8;
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 12px;
}

.period-card {
    background: #F1F8FF;
    border-radius: 12px;
    padding: 12px 5px;
    text-align: center;
    min-height: 145px;
}

.period-name {
    font-size: 15px;
    color: #6485A0;
    font-weight: 700;
}

.period-icon {
    font-size: 29px;
}

.period-temp {
    font-size: 20px;
    font-weight: 800;
    color: #28577D;
}

.period-info {
    font-size: 12px;
    color: #7794AC;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DDECF8;
    border-radius: 15px;
    padding: 15px;
}

div.stButton > button {
    background-color: #75B9EA;
    color: white;
    border-radius: 12px;
    border: none;
    font-weight: 700;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 9. 제목
# ==========================================

st.markdown(
    '<div class="main-title">☁️ 오늘의 날씨</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '기상청 단기예보 데이터를 활용한 우리 동네 날씨'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# 10. API 키 확인
# ==========================================

try:
    API_KEY = st.secrets["kma_api"]
except Exception:
    st.error(
        "API 인증키를 찾을 수 없습니다. "
        "Streamlit Cloud의 Settings → Secrets에서 "
        "kma_api를 확인해 주세요."
    )
    st.stop()


# ==========================================
# 11. 지역 선택
# ==========================================

st.subheader("📍 지역 선택")

col1, col2 = st.columns(2)

with col1:
    sido = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:
    sigungu = st.selectbox(
        "시·군·구 선택",
        list(REGIONS[sido].keys())
    )

lat, lon = REGIONS[sido][sigungu]

nx, ny = convert_to_grid(lat, lon)

st.caption(
    f"선택 지역: {sido} {sigungu} "
    f"| 기상청 격자 좌표: ({nx}, {ny})"
)

# ==========================================
# 12. 새로고침
# ==========================================

if st.button("🔄 날씨 새로고침", use_container_width=True):
    fetch_weather.clear()
    st.rerun()


# ==========================================
# 13. 날씨 데이터 가져오기
# ==========================================

with st.spinner("기상청 날씨 데이터를 불러오는 중입니다..."):

    try:
        weather_items, base_time = fetch_weather(
            nx, ny, API_KEY
        )

        weather_df = make_weather_table(weather_items)

    except Exception as e:
        st.error(f"날씨 정보를 가져오지 못했습니다.\n\n{e}")
        st.info(
            "API 인증키, 활용 신청 상태, "
            "API 호출 횟수와 응답 상태를 확인해 주세요."
        )
        st.stop()


# ==========================================
# 14. 오늘의 날씨
# ==========================================

now = datetime.now(KST)
today = now.date()

today_df = weather_df[
    weather_df["fcstDate"] == pd.Timestamp(today)
].copy()

st.divider()

st.subheader("🌤️ 오늘의 날씨")

if today_df.empty:
    st.warning(
        "오늘 날짜의 예보 자료가 없습니다. "
        "새로고침하거나 잠시 후 다시 시도해 주세요."
    )
    st.stop()

today_df["hour"] = (
    today_df["fcstTime"].str[:2].astype(int)
)

today_df["difference"] = abs(
    today_df["hour"] - now.hour
)

current = today_df.sort_values(
    "difference"
).iloc[0]

weather_name, weather_icon = get_weather_info(current)

temp = get_number(current, "TMP")
pop = get_number(current, "POP")
reh = get_number(current, "REH")
wsd = get_number(current, "WSD")

tmn_values = [
    get_number(row, "TMN")
    for _, row in today_df.iterrows()
]

tmx_values = [
    get_number(row, "TMX")
    for _, row in today_df.iterrows()
]

temps = [
    get_number(row, "TMP")
    for _, row in today_df.iterrows()
]

tmn_values = [x for x in tmn_values if x is not None]
tmx_values = [x for x in tmx_values if x is not None]
temps = [x for x in temps if x is not None]

min_temp = min(tmn_values) if tmn_values else (
    min(temps) if temps else None
)

max_temp = max(tmx_values) if tmx_values else (
    max(temps) if temps else None
)

temp_text = f"{temp:.1f}°" if temp is not None else "--°"

st.markdown(f"""
<div class="weather-hero">
    <div style="font-size:18px; color:#6485A0;">
        {sido} {sigungu}
    </div>
    <div style="font-size:65px; margin-top:10px;">
        {weather_icon}
    </div>
    <div class="hero-temp">{temp_text}</div>
    <div class="hero-weather">{weather_name}</div>
    <div style="margin-top:12px; color:#7794AC;">
        {today.strftime("%Y년 %m월 %d일")}
        · {current["fcstTime"][:2]}시 기준 예보
    </div>
</div>
""", unsafe_allow_html=True)

st.caption(
    "※ 표시된 기온은 현재 관측 실황이 아닌 "
    "가장 가까운 시간대의 단기예보 값입니다."
)

# ==========================================
# 15. 오늘의 주요 날씨 정보
# ==========================================

m1, m2, m3 = st.columns(3)

m1.metric(
    "🌡️ 최저 기온",
    f"{min_temp:.1f}°C" if min_temp is not None else "-"
)

m2.metric(
    "🔥 최고 기온",
    f"{max_temp:.1f}°C" if max_temp is not None else "-"
)

m3.metric(
    "☔ 강수확률",
    f"{pop:.0f}%" if pop is not None else "-"
)

m4, m5 = st.columns(2)

m4.metric(
    "💧 습도",
    f"{reh:.0f}%" if reh is not None else "-"
)

m5.metric(
    "💨 풍속",
    f"{wsd:.1f} m/s" if wsd is not None else "-"
)


# ==========================================
# 16. 3일 날씨 예보
# ==========================================

st.divider()

st.subheader("📅 3일 날씨 예보")

st.caption(
    "오늘을 포함한 3일간의 아침·정오·저녁 예보입니다."
)

periods = [
    ("아침", 6),
    ("정오", 12),
    ("저녁", 18)
]

forecast_dates = [
    today + timedelta(days=i)
    for i in range(3)
]

day_columns = st.columns(3)

for i, forecast_date in enumerate(forecast_dates):

    with day_columns[i]:

        st.markdown(
            '<div class="day-card">',
            unsafe_allow_html=True
        )

        day_label = ["오늘", "내일", "모레"][i]

        st.markdown(
            f"### {day_label}"
        )

        st.markdown(
            f"<span style='color:#7895AD;'>"
            f"{forecast_date.strftime('%m월 %d일')} "
            f"({['월','화','수','목','금','토','일'][forecast_date.weekday()]})"
            f"</span>",
            unsafe_allow_html=True
        )

        day_data = weather_df[
            weather_df["fcstDate"] == pd.Timestamp(forecast_date)
        ]

        day_temps = [
            get_number(row, "TMP")
            for _, row in day_data.iterrows()
        ]

        day_temps = [
            x for x in day_temps if x is not None
        ]

        day_min = min(day_temps) if day_temps else None
        day_max = max(day_temps) if day_temps else None

        if day_min is not None and day_max is not None:
            st.markdown(
                f"**최저 {day_min:.1f}°C "
                f" / 최고 {day_max:.1f}°C**"
            )

        for period_name, target_hour in periods:

            row = get_period_data(
                weather_df,
                forecast_date,
                target_hour
            )

            if row is None:
                st.info(
                    f"{period_name}: 예보 자료 없음"
                )
                continue

            name, icon = get_weather_info(row)

            period_temp = get_number(row, "TMP")
            period_pop = get_number(row, "POP")

            t = (
                f"{period_temp:.1f}°C"
                if period_temp is not None
                else "-"
            )

            p = (
                f"강수확률 {period_pop:.0f}%"
                if period_pop is not None
                else "강수확률 정보 없음"
            )

            st.markdown(
                f"""
                <div class="period-card">
                    <div class="period-name">
                        {period_name}
                    </div>
                    <div class="period-icon">
                        {icon}
                    </div>
                    <div class="period-temp">
                        {t}
                    </div>
                    <div style="font-size:13px;color:#527C9D;">
                        {name}
                    </div>
                    <div class="period-info">
                        {p}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )


# ==========================================
# 17. 데이터 출처
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#819BB0;
    font-size:13px;
    padding:15px;
">
    ☁️ 오늘의 날씨<br>
    데이터 출처: 기상청 단기예보 조회서비스<br>
    공공데이터포털 Open API
</div>
""", unsafe_allow_html=True)

st.caption(
    f"사용한 예보 발표 기준 시각: {base_time}"
)
