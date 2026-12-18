# 가상 펫 게임: 레퍼런스 분석과 방향성·목표

작성일: 2026-12-01 · 대상: 1인 개발, Godot 4.x, Google Play 출시(Steam 병행 검토)

---

## 0. 결론 한 장

> **방향 변경 (2026-12-17):** 주인이 §4-1의 B(생활 기록형)에 가까운 방향을 골랐다. Finch와의 차이는 [게임 기획 §0-1](../design/game-plan.md)에 적었다. 아래 결론은 12월 1일 기준이다.

**방향:** 내가 없는 동안에도 자기 삶을 사는 작은 친구. 돌아오면 그동안의 이야기와 선물이 기다린다. 내가 어떻게 대했는지에 따라 다른 모습의 어른으로 자란다.

| 항목 | 결정(안) | 근거 |
| --- | --- | --- |
| 핵심 재미 | 관찰·방치형: 비운 사이의 일을 돌아와서 확인한다 | 성공작 공통 패턴 1번(§3). 1인 개발로 만들 수 있다 |
| 차별점 | 대하는 방식에 따른 성장 분기 + 비운 사이 쌓이는 짧은 이야기 | 수집과 분기가 장기 목표가 된다. 이야기는 감정 몰입을 만든다(Bird Alone) |
| 방치 결과 | 죽음 없음. 삐짐처럼 되돌릴 수 있는 상태와 성장 분기 변화만 | 실패 패턴 3(§2). Bandai도 2025 신작에서 죽음 대신 분기로 바꿨다 |
| 앱 밖 노출 | 1차 알림, 2차 Android 홈 화면 위젯 | Finch, Widgetable의 재방문 동력(§3) |
| 수익 | 무료 + 꾸미기 인앱 결제 + 선택형 후원 구독. 보상형 광고는 선택 사항 | 돌봄을 유료로 막은 게임은 실패했다(§2) |
| 서버 | 출시 시점에는 없음(완전 오프라인) | 서버에 의존하던 펫 게임은 운영비 때문에 문을 닫았다(§2) |
| 2차 채널 | Steam 데스크톱 상주 모드(작업하는 동안 화면 구석에 사는 펫) | Rusty's Retirement는 1인 개발로 55만 장 이상 팔렸다(§3) |
| 획득 | 유료 광고(UA) 0. 영상 크리에이터, 일본어 현지화, Steam 축제 | 1인 펫 게임은 자연 유입이 거의 없다. 크리에이터 영상 한 편이 판도를 바꿨다(§2) |

**측정 목표(§6):** 소프트 런칭에서 D1 40% / D7 15% / D30 5%가 목표다. **D7 8% 미만이면 핵심 루프를 다시 설계한다.**

---

## 1. 이 문서를 읽는 법

- **증거 강도:** 강함 = 공식 수치나 여러 출처가 일치함 · 중간 = 언론이나 분석사 추정 · 일화 = 리뷰나 개인 증언
- **수치 표시:** [공식] 회사 발표 · [추정] 분석사 추정 · [미확인] 원문을 열어 보지 못함
- **한계:**
  - 진짜로 묻힌 게임은 데이터가 남지 않는다. 그래서 실패 사례는 기록이 공개된 게임으로 골랐다. 생존자 편향을 감안해야 한다.
  - 펫 장르 단독의 재방문율 벤치마크는 찾지 못했다. 전체 모바일 게임 벤치마크로 대신한다.

---

## 2. 실패 패턴: 왜 묻혔나

### 2-1. 사례

| 사례 | 무슨 일이 있었나 | 근본 원인 |
| --- | --- | --- |
| [Peridot](https://mobilegamer.biz/niantic-is-closing-its-virtual-pet-game-peridot/) (Niantic, 2023~2026) | 새 펫을 부화하려면 유료 아이템이 필요했다. 부정 리뷰가 몰렸고 3년간 190만 다운로드, 인앱 결제 290만 달러[추정]. 2026년 8월 종료 | 정을 붙이는 핵심 행동을 유료로 막았다. AR 기술은 재방문 이유가 되지 못했다 |
| [Tamagotchi L.i.f.e.](https://toucharcade.com/2013/04/05/tamagotchi-l-i-f-e-lets-you-relive-the-iconic-virtual-pets-constant-nagging-with-constant-push-notifications/) (Bandai, 2013) | 2~5분마다 알림을 보냈다. 이듬해 종료 | 원작 기기의 압박을 폰에 그대로 옮겼다 |
| [My Tamagotchi Forever](https://apptrigger.com/2018/03/19/my-tamagotchi-forever-annoying) (Bandai, 2018) | 보상 두 배, 음식 해금, 방 이동까지 광고를 보게 했다. 에너지 제한까지 있었다[미확인: 리뷰 원문 접근 불가] | 돌봄에 광고와 대기를 걸었고, 루프가 얕았다 |
| [Tamagotchi Uni 앱](https://screenwiseapp.com/media/tamagotchi-uni-app) | 부모 리뷰 사이트가 "모바일 펫 함정"이라고 비판했다. 대기 타이머와 유료 보석, 죄책감 알림이 문제였다 | 죄책감과 과금을 엮으면 '약탈적'으로 읽혀 평판이 떨어진다 |
| [Miitomo](https://www.pocketgamer.biz/miitomo-retention/) (Nintendo) | 두 달 만에 하루 접속자 74% 감소, 주간 이탈률 48%. 2년 만에 종료 | 첫인상 뒤에 성장과 장기 목표가 없었다 |
| [PetVille](https://techcrunch.com/2012/12/30/zynga-shuts-down-petville-fishville-mafia-wars-2/) (Zynga) | 페이스북 좋아요 750만, 하루 이용자 약 6만[미확인]. 2012년 종료 | 다운로드 대비 실이용자가 적었고 라이브 운영비를 감당하지 못했다 |
| [Pet Society](https://en.wikipedia.org/wiki/Pet_Society) (EA) | 이용자 감소로 2013년 종료. 남은 게임 재화는 소멸했다 | 서버 의존. 회사의 우선순위가 바뀌자 함께 사라졌다 |
| [Neopets: Treasure Keepers](https://www.adweek.com/performance-marketing/meteor-games-sunsets-neopets-treasure-keepers-allegedly-cuts-staff/) (2011) | 출시 한 달 뒤 월 30만 명이 정점이었고 이후 하락했다 | 유명 IP도 출시 직후 정점에서 버티지 못했다 |
| [Moshi Monsters](https://techcrunch.com/2014/11/13/mind-candy-reports-losses-as-moshi-fades-and-it-pins-hopes-on-warriors) | 최고 8천만 명. 매출 35% 감소 후 적자로 돌아섰다 | 아동 유행에 기댔고 모바일 전환을 놓쳤다 |
| [Flufftopia](https://www.gamedeveloper.com/business/flufftopia-postmortem-an-itch-io-game-by-the-numbers) (1인 개발) | 첫날 60, 1년 누적 4,487 다운로드. 브라질 크리에이터 영상 하나가 이틀에 1,500을 만들었다 | 마케팅이 없으면 자연 유입은 0에 가깝다 |
| [Tsuki's Odyssey](https://appgoblin.info/apps/com.hyperbeard.odyssey) | 안드로이드 약 970만 설치에도 월 매출 1만 달러 미만[추정] | 사랑받았지만 살 만한 것이 분명하지 않았다 |

### 2-2. 실패 패턴과 대응

| # | 패턴 | 증거 강도 | 우리 게임의 대응 |
| --- | --- | --- | --- |
| F1 | **몇 주가 지나면 다시 들어올 이유가 없다.** 돌봄 루프만으로는 소진된다 | 강함 | 성장 분기, 수집 도감, 비운 사이 이야기를 장기 목표로 둔다 |
| F2 | **돌봄을 돈이나 광고로 막는다** | 중간 | 먹이기, 놀아주기, 부화는 항상 무료. 광고는 보상형으로만, 선택 사항으로 |
| F3 | **죄책감 알림과 죽음** | 일화~중간 | 죽음 없음. 알림은 하루 최대 2회, 사용자가 시간을 정한다 |
| F4 | **소수가 점유한 시장에 묻힌다.** Android 펫 상위 5개 중 4개가 Talking Tom 시리즈다([Sensor Tower](https://sensortower.com/blog/2025-q4-android-top-5-virtual-pet-units-us-62f83d1bf5dff39390bc09c4)) | 중간 | 정면 경쟁을 피한다. 크리에이터 영상, 위젯, 데스크톱 모드처럼 다른 진입로를 쓴다 |
| F5 | **서버와 라이브 운영에 의존한다** | 강함 | 출시 시점에는 완전 오프라인. 클라우드 저장은 나중에 선택 기능으로 |
| F6 | **아동 유행에 의존한다** | 중간 | 핵심 대상을 20~30대 성인으로 잡는다(아래 §5-1) |
| F7 | **사랑받는데 돈이 안 된다** | 중간 | 처음부터 '사고 싶은 것'을 설계한다: 꾸미기, 후원 구독 |

---

## 3. 성공 패턴: 왜 잘됐나

### 3-1. 사례 요약

| 게임 | 핵심 루프 | 비운 사이 | 방치 처리 | 수익 | 규모 |
| --- | --- | --- | --- | --- | --- |
| [Finch](https://www.engadget.com/apps/this-self-care-virtual-pet-is-helping-me-get-my-act-together-160027169.html) | 내가 정한 생활 목표를 달성하면 재화를 받아 꾸민다 | 새가 모험을 다녀온다 | 벌 없음. 연속 기록만 끊긴다 | 구독(핵심 기능은 무료) | 월 약 100만 달러[추정], D1 54% / D7 37%[추정·미확인] |
| [Neko Atsume](https://en.wikipedia.org/wiki/Neko_Atsume) | 먹이를 두고 나간다. 돌아오면 누가 왔는지 보고 사진을 찍는다 | 고양이들이 방문한다 | 아무것도 죽지 않는다 | 인앱 결제. 2편에 구독 추가 | 목표는 연 5만 다운로드였는데 1년 만에 1천만이 됐다[공식]. 마케팅 없이 일본에서 먼저 퍼졌다 |
| [Cats & Soup](https://www.pocketgamer.com/cats-soup/60m-downloads/) | 방치형 경영. 소리(ASMR)와 그림이 강점 | 계속 생산한다 | 없음 | 광고 + 인앱 결제 | 6천만 다운로드. 다운로드 기록마다 이벤트를 열었다 |
| [Pokémon Sleep](https://www.pocketgamer.biz/pokmon-sleep-surpasses-230m-in-three-years/) | 하룻밤 수면 측정, 아침에 결과 확인 | 자는 동안이 곧 플레이 | 없음 | 무료 + 월 9.99달러 패스 | 첫해 1억 달러, 3년 누적 2.35억 달러[추정]. 매출의 약 70%가 일본 |
| [Widgetable](https://appfigures.com/resources/insights/20230721/2-are-widgets-making-a-comeback-widgetable-is) | 홈 화면 위젯 속 펫을 친구나 연인과 함께 키운다 | 위젯에 늘 보인다 | 없음 | 연 구독, 알 판매 | 2023년 광고 없이 하루 다운로드 3.5만 → 15만, 미국 5위 |
| [Bird Alone](http://www.148apps.com/reviews/bird-alone-review/) | 새가 하루 1~2번 말을 건다. 한 번에 2분 | 알림으로 부른다 | 없음 | 무료 시작, 전체판 2.99달러 | 1인 개발, 애플 디자인 어워드 2021 |
| [Tamagotchi Paradise](https://www.engadget.com/gaming/tamagotchi-paradise-trades-stressful-virtual-pet-parenting-for-nature-and-tranquility-130049511.html) (2025) | 돌봄 실수가 죽음 대신 어른 모습을 바꾼다 | 기기 | 분기로 반영 | 기기 판매(약 45달러) | 첫 주 판매가 목표의 150%[미확인] |
| [Rusty's Retirement](https://newsletter.gamediscover.co/p/how-rustys-retirement-idle-farmed) (Steam) | 화면 아래에 사는 방치형 농장 | 작업하는 동안 돌아간다 | 없음 | 유료(약 7달러) | 1인 개발. 3주 만에 20만, 이후 55만 장 이상[미확인] |
| [Bongo Cat](https://wnhub.io/news/stores-and-publishing/item-48117) (Steam) | 작업 표시줄의 고양이가 타이핑에 맞춰 두드린다 | 아이템이 떨어진다 | 없음 | 무료, 아이템 거래 | 동시 접속 19만이지만 순수익은 월 2~4천 달러. 마케팅 채널로 쓴다 |

### 3-2. 성공 패턴과 1인 개발 가능 여부

| # | 패턴 | 1인 가능 | 우리 게임에 반영 |
| --- | --- | --- | --- |
| S1 | **비운 시간이 곧 콘텐츠다.** 돌아오면 무엇이 죽었나가 아니라 누가 왔나를 확인한다 | O | 핵심 루프의 중심(§4) |
| S2 | **방치 벌이 약하거나 없다.** Bandai도 원작 공식을 완화했다 | O | 죽음 없음, 분기로 반영 |
| S3 | **짧게(1~3분) 하루 여러 번.** 실시간 타이머가 간격을 만든다 | O | 하루 3~5회, 1회 2분 이내 |
| S4 | **수집 완성이 장기 목표가 된다** | O(그림 작업량이 관건) | 성장 분기 도감 + 이야기 도감 |
| S5 | **기기 표면에 산다.** 위젯, 작업 표시줄, 화면 구석 | O | 알림 → Android 위젯 → Steam 데스크톱 모드 |
| S6 | **가벼운 의미 부여.** 자기관리, 수면, 외로움 | O | 따뜻한 정서. 현실 연동은 나중에 선택 기능으로(§5-3) |
| S7 | **공정한 과금.** 꾸미기, 선택형 구독, 저렴한 전체판 | O | §7 |
| S8 | **공유하기 좋은 장면 + 일본·아시아 강세** | 부분(현지화 필요) | 스크린숏으로 남기고 싶은 순간을 설계한다. 한국어·일본어·영어로 출시 |
| S9 | **이벤트 중심 라이브 운영** | X(대형 팀의 강점) | 계절과 명절 단위로 축소한다 |
| S10 | **IP와 유통 채널이라는 해자** | X | 포기한다. 캐릭터 자체의 매력으로 승부한다 |

---

## 4. 방향성

### 4-1. 후보 비교

| 기준 | A. 관찰·방치 + 성장 분기 | B. 현실 생활 연동(Finch형) | C. 정통 돌봄(Pou형) |
| --- | --- | --- | --- |
| 1인 개발 범위 | 적정 | 큼: 건강 데이터 연동, 권한, 개인정보 처리 | 작음 |
| 경쟁 강도 | 중간(Neko Atsume, Tsuki 계열) | 높음(Finch가 강함) | 매우 높음(Talking Tom, Pou와 수많은 복제작) |
| 재방문 동력 | 비운 사이 결과, 분기, 수집 | 생활 습관 자체 | 수치 관리(가장 빨리 소진됨) |
| 수익성 | 중간: 꾸미기, 후원 | 높음: 구독 | 낮음: 광고 |
| Steam 확장 | 좋음(데스크톱 상주) | 약함 | 보통 |
| 실패 패턴 노출 | F1(분기와 이야기로 대응) | F4(Finch와 정면 경쟁) | F1, F2, F4 |

**선택: A.** B의 장점(생활과의 연결)은 걸음 수 보너스 같은 선택 기능으로 나중에 흡수한다. C는 고르지 않는다.

### 4-2. 포지셔닝

- **한 문장:** "내가 없을 때도 자기 하루를 사는 작은 친구. 내가 어떻게 대했는지가 그 아이의 어른 모습이 된다."
- **누구를 위한 게임인가:** 20~30대. 부담 없는 힐링을 원하고, 하루에 몇 번 1~2분씩 폰을 여는 사람.
- **경쟁작과 무엇이 다른가:**
  - Neko Atsume에는 한 아이와의 관계가 없다. 우리 게임에는 한 아이와의 관계와 그 결과(분기)가 있다.
  - Tamagotchi Paradise는 기기가 따로 필요하다. 우리 게임은 폰 하나와 데스크톱으로 된다.
  - Finch는 생활 관리 도구다. 우리 게임은 순수한 게임이고, 생활 관리를 강요하지 않는다.

---

## 5. 핵심 루프 초안(방향 검증용)

### 5-1. 하루 흐름
1. **아침(1~2분):** 열면 밤사이 일어난 일이 한 장면으로 보인다. 예: "밤에 정원에서 반딧불이를 따라갔어". 선물이나 수집품을 받는다.
2. **낮(수시로 30초):** 간식 주기, 쓰다듬기, 놀이 한 번. 내가 고른 행동이 성격 수치에 쌓인다.
3. **저녁(1~2분):** 오늘 무엇을 할지 하나 골라 준다. 예: 산책, 책 읽기, 요리. 내가 없는 동안 그 결과가 만들어진다.
4. **비운 사이:** 실시간으로 흘러간다. 다만 하루 상한을 둬서 오래 비웠다고 손해 보지도, 이득 보지도 않게 한다.

### 5-2. 장기 구조
- **성장 분기:** 아기 → 어린이 → 어른의 3단계로, 약 2~3주가 한 사이클이다(초안). 대하는 방식의 조합에 따라 어른 모습이 N종으로 갈린다.
- **다음 세대:** 어른이 되면 '독립'해서 도감에 남고, 새 아이를 키운다. 죽음 대신 졸업이고, 이것이 반복 플레이의 동력이다.
- **도감:** 어른 모습 도감, 이야기 장면 도감, 꾸미기 도감.

### 5-3. 방치 규칙
- 3일 이상 오지 않으면 삐진다. 달래면 하루 안에 풀린다. 그동안 성장은 멈춘다.
- 오래 방치한 경험도 분기 조건 중 하나가 된다. 예: 독립심이 강한 어른. 벌이 아니라 다른 결과다.

### 5-4. 아직 검증되지 않은 가정
- 분기 N종을 1인 그림 작업으로 감당할 수 있는가. 예: 첫 출시에 8종, 이후 계절마다 2종씩.
- 비운 사이 이야기를 몇 개나 써야 반복으로 느껴지지 않는가. 조합형 문장 생성을 검토한다.

---

## 6. 목표(측정 가능한 기준)

### 6-1. 재방문율
- **벤치마크(전 장르):** [GameAnalytics 2026](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game)
  - D1: 중앙값 약 22%, 상위 25% 약 30%, 상위 10% 약 40%
  - D7: 중앙값 4% 미만, 상위 10% 11~12%
  - D30: 중앙값 약 0.7%, 상위 25% 약 1.7%
- **천장 참고:** Finch D1 54% / D7 37%[추정·미확인]

펫 게임은 매일 들어오게 만드는 장르라 전 장르 중앙값보다 높아야 정상이다.

| 지표 | 최소선(이하면 루프 재설계) | 목표 | 근거 |
| --- | --- | --- | --- |
| D1 | 30% | 40% | 상위 25%~10% |
| D7 | 8% | 15% | 상위 10%보다 위 |
| D30 | 2% | 5% | 상위 25%의 약 1.2~3배 |
| 하루 접속 횟수 | 2회 | 3~5회 | 상위 25%가 하루 5.3회 |
| 1회 세션 | - | 1~3분 | 짧고 잦게(S3) |

### 6-2. 단계별 관문
1. **프로토타입:** 지인 10~20명이 2주 동안 사용한다. **7일째 매일 들어오는 사람 50% 이상**이면 통과. 실패하면 루프를 고친다.
2. **비공개 테스트:** Google Play 비공개 테스트(신규 계정은 12명×14일 필수)로 D1과 D7을 측정한다. **D7 8% 이상**이면 진행한다.
3. **소프트 런칭:** 1~2개국에서 위 표의 목표를 확인한다. 인앱 결제 전환율도 측정한다.
4. **정식 출시:** 한국어·일본어·영어로 내고, 크리에이터에게 연락하고, Steam 데스크톱 모드 계획을 확정한다.

### 6-3. 수익 목표(현실 기준)
- 구독 앱 중 2년 안에 월 1천 달러에 도달하는 비율은 약 20%, 월 1만 달러는 약 5%다([RevenueCat 2025](https://www.revenuecat.com/state-of-subscription-apps-2025)).
- **1년 차 목표: 월 1천 달러(약 140만 원).** 이것도 상위 20% 수준의 도전 목표다.
- 유료 설치 단가가 iOS 4.83달러, Android 0.65달러이고, 캐주얼 게임은 30일 안에 광고비의 15~47%만 회수한다([Liftoff](https://liftoff.ai/?p=35032)). **그래서 유료 광고는 하지 않는다.**

---

## 7. 수익 모델

| 항목 | 내용 | 이유 |
| --- | --- | --- |
| 무료로 두는 것 | 모든 돌봄, 부화, 분기, 기본 도감 | F2 |
| 꾸미기 인앱 결제 | 옷, 방, 계절 테마 | 받아들여지는 과금(S7) |
| 후원 구독(선택) | 월 2~3천 원대. 테마 추가, 이야기 확장, 위젯 스킨 | Finch와 Neko Atsume 2가 쓰는 모델 |
| 보상형 광고(선택) | 하루 몇 회, 꾸미기 재화로만 보상 | 돌봄에는 걸지 않는다 |
| Steam | 5~10달러 유료 데스크톱판 | Rusty's Retirement 모델. Bongo Cat처럼 무료로 내면 화제는 되어도 돈은 안 된다 |

---

## 8. 기술 실현성과 작업 순서(Godot 4.x)

| 순서 | 기능 | 상태 |
| --- | --- | --- |
| 1 | 로컬 알림 | 기존 플러그인 있음([Notification Scheduler](https://store.godotengine.org/asset/cengiz/notification-scheduler-plugin/), MIT) |
| 1 | 오프라인 시간 흐름 | 직접 구현. 기기 시계를 조작하면 바뀌므로 하루 상한과 시계 역행 감지로 막는다([Godot Time 문서](https://docs.godotengine.org/en/stable/classes/class_time.html)) |
| 2 | Android 홈 화면 위젯 | 플러그인 없음. Kotlin으로 직접 작성해야 하고 작업량은 중간([Android 플러그인 문서](https://docs.godotengine.org/en/stable/tutorials/platform/android/android_plugin.html)) |
| 3 | Steam 데스크톱 상주 모드 | Godot의 투명 창과 항상 위 표시 기능으로 가능. 같은 코드베이스를 쓴다 |
| 4 | 걸음 수 연동(선택) | iOS는 [HealthKit 플러그인](https://somnigamestudios.github.io/godot-healthkit-plugin/) v1.0이 있다. Android Health Connect는 직접 구현해야 한다 |
| 보류 | iOS 위젯 | Godot iOS 플러그인으로는 위젯 확장을 추가할 수 없다. 빌드할 때마다 직접 붙여야 해서 유지 비용이 크다 |

---

## 9. 출시와 획득

- **크리에이터 영상:** 1인 개발 펫 게임에서 가장 효과가 컸던 경로다(Flufftopia). 출시 전에 연락할 목록을 만든다.
- **공유 장면 설계:** 성장 분기 공개 순간, 이야기 장면을 스크린숏 카드로 바로 저장하게 한다.
- **현지화:** 처음부터 한국어·일본어·영어로 낸다. 일본은 Neko Atsume와 Pokémon Sleep에서 매출과 확산의 중심이었다.
- **Steam:** Next Fest와 Idler Fest에 참가한다. 다만 한 주에 방치형 게임이 54개 나온 적도 있을 만큼 포화 상태라, 데모 품질과 첫인상이 관건이다([PC Gamer](https://pcgamer.com/gaming-industry/steam-week-in-review-54-idle-games-released-on-steam-last-week-and-many-look-eerily-similar)).

---

## 10. 하지 않을 것

- 돌봄, 부화, 성장을 유료 결제나 광고 시청으로 막지 않는다.
- 펫을 죽이지 않는다. 죄책감 문구를 쓰지 않는다.
- 알림을 하루 2회 넘게 보내지 않는다. 기본값은 사용자가 정한 시간이다.
- 출시 시점에 서버를 두지 않는다. 라이브 이벤트 운영도 하지 않는다.
- 유료 광고(UA)를 하지 않는다.
- 에너지나 대기 타이머를 팔지 않는다.
- 아동을 주 대상으로 삼지 않는다. 주 대상이 아동이면 Google Play 가족 정책과 광고 제한이 적용된다.

---

## 11. 리스크와 남은 결정

| 항목 | 내용 | 정해야 할 시점 |
| --- | --- | --- |
| 캐릭터 | 이 장르의 승부는 캐릭터 매력이다. 외형, 성격, 세계관이 미정이다 | 프로토타입 전 |
| 분기 그림 작업량 | 어른 모습 N종 × 꾸미기 호환. 1인이 감당할 수 있는지 | 프로토타입 중 |
| 이야기 분량 | 반복감 없이 몇 주를 버틸 수 있는지 | 비공개 테스트 |
| 수익 검증 | 꾸미기와 후원만으로 Tsuki처럼 매출이 안 나오는 함정을 피할 수 있는지 | 소프트 런칭 |
| Steam 시점 | 모바일 검증 후에 할지, 동시에 할지 | 비공개 테스트 이후 |

---

## 출처

**실패 사례**
- [Mobilegamer.biz – Peridot 종료](https://mobilegamer.biz/niantic-is-closing-its-virtual-pet-game-peridot/) · [PocketGamer.biz – Peridot](https://www.pocketgamer.biz/niantic-to-shut-down-peridot-mobile-as-ar-ambitions-shift-beyond-smartphones/)
- [TouchArcade – Tamagotchi L.i.f.e. 알림](https://toucharcade.com/2013/04/05/tamagotchi-l-i-f-e-lets-you-relive-the-iconic-virtual-pets-constant-nagging-with-constant-push-notifications/)
- [AppTrigger – My Tamagotchi Forever](https://apptrigger.com/2018/03/19/my-tamagotchi-forever-annoying)
- [Screenwise – Tamagotchi Uni 앱](https://screenwiseapp.com/media/tamagotchi-uni-app)
- [PocketGamer.biz – Miitomo 재방문율](https://www.pocketgamer.biz/miitomo-retention/)
- [TechCrunch – PetVille 종료](https://techcrunch.com/2012/12/30/zynga-shuts-down-petville-fishville-mafia-wars-2/)
- [Wikipedia – Pet Society](https://en.wikipedia.org/wiki/Pet_Society)
- [Adweek – Neopets Treasure Keepers](https://www.adweek.com/performance-marketing/meteor-games-sunsets-neopets-treasure-keepers-allegedly-cuts-staff/)
- [TechCrunch – Moshi Monsters](https://techcrunch.com/2014/11/13/mind-candy-reports-losses-as-moshi-fades-and-it-pins-hopes-on-warriors)
- [Game Developer – Flufftopia 회고](https://www.gamedeveloper.com/business/flufftopia-postmortem-an-itch-io-game-by-the-numbers)
- [AppGoblin – Tsuki's Odyssey](https://appgoblin.info/apps/com.hyperbeard.odyssey)
- [Sensor Tower – 2025 Q4 Android 펫 앱 상위 5](https://sensortower.com/blog/2025-q4-android-top-5-virtual-pet-units-us-62f83d1bf5dff39390bc09c4)

**성공 사례**
- [Engadget – Finch](https://www.engadget.com/apps/this-self-care-virtual-pet-is-helping-me-get-my-act-together-160027169.html) · [Adapty – Finch](https://adapty.io/paywall-library/finch/) · [Deconstructor of Fun – Finch](https://www.deconstructoroffun.com/blog/x0hd2ssr80y5n7gv0w967pg7hwd7tl)
- [Wikipedia – Neko Atsume](https://en.wikipedia.org/wiki/Neko_Atsume) · [nippon.com – Neko Atsume](https://nippon.com/en/nipponblog/m00083) · [App Store – Neko Atsume 2](https://apps.apple.com/us/app/neko-atsume-2/id6499131935)
- [PocketGamer – Cats & Soup 6천만](https://www.pocketgamer.com/cats-soup/60m-downloads/)
- [PocketGamer.biz – Pokémon Sleep 3년](https://www.pocketgamer.biz/pokmon-sleep-surpasses-230m-in-three-years/) · [Pokémon Press – 1주년](https://press.pokemon.com/en/Pokemon-Sleep-Celebrates-One-Year-Anniversary-and-Twenty-Million-Downl)
- [Appfigures – Widgetable](https://appfigures.com/resources/insights/20230721/2-are-widgets-making-a-comeback-widgetable-is)
- [148Apps – Bird Alone](http://www.148apps.com/reviews/bird-alone-review/)
- [Bandai Namco IR – 다마고치 1억 대](https://www.bandainamco.co.jp/en/ir/library/newsletter82_special.html) · [Engadget – Tamagotchi Paradise](https://www.engadget.com/gaming/tamagotchi-paradise-trades-stressful-virtual-pet-parenting-for-nature-and-tranquility-130049511.html)
- [GameDiscoverCo – Rusty's Retirement](https://newsletter.gamediscover.co/p/how-rustys-retirement-idle-farmed) · [wnhub – Bongo Cat 수익](https://wnhub.io/news/stores-and-publishing/item-48117)
- [Android Police – Pou 5억(2017)](https://www.androidpolice.com/2017/05/15/pou-lebanese-developed-tamagotchi-like-game-reaches-500-million-downloads-play-store/)

**시장, 벤치마크, 기술**
- [GameAnalytics 2026 요약](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game) · [Gamigion – 2025 벤치마크](https://www.gamigion.com/mobile-gaming-benchmarks-2025/)
- [RevenueCat – State of Subscription Apps 2025](https://www.revenuecat.com/state-of-subscription-apps-2025)
- [AppsFlyer – 마케팅·수익화 리포트](https://www.appsflyer.com/resources/reports/app-marketing-monetization-report/?lang=en-US)
- [Liftoff – 캐주얼 게임 ROAS](https://liftoff.ai/?p=35032) · [PocketGamer.biz – CPI](http://www.pocketgamer.biz/74-of-midcore-installs-come-from-ads-in-casual-games-as-ios-cpi-hits-483/)
- [Sensor Tower – 2025 게임 시장](https://sensortower.com/press/press-release-sensor-tower-state-of-gaming-gaming-drove-52-billion-downloads-82b-iap-revenue-on-mobile-and-12b-premium-revenue-on-steam) · [Sensor Tower – 한국 2H2025](https://sensortower.com/ko/blog/2H2025-mobile-games-recap-in-Korea)
- [PC Gamer – Steam 방치형 포화](https://pcgamer.com/gaming-industry/steam-week-in-review-54-idle-games-released-on-steam-last-week-and-many-look-eerily-similar) · [Kotaku – Desktop Defender](https://kotaku.com/steam-next-fests-most-unlikely-breakout-only-requires-a-fraction-of-your-screen-and-attention-2000639943)
- [Godot – Notification Scheduler](https://store.godotengine.org/asset/cengiz/notification-scheduler-plugin/) · [Godot – Android 플러그인](https://docs.godotengine.org/en/stable/tutorials/platform/android/android_plugin.html) · [Godot – Time](https://docs.godotengine.org/en/stable/classes/class_time.html) · [Godot HealthKit 플러그인](https://somnigamestudios.github.io/godot-healthkit-plugin/)
