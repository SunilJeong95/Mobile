# 캐릭터 레퍼런스 분석: 왜 사랑받고 왜 묻히나

작성일: 2026-12-01 · 전제: 도트(픽셀아트), 20~30대 한·일·글로벌 대상, 관찰·방치형 펫 게임([방향 문서](virtual-pet-references.md))

증거 강도 표시: 강함 = 수치나 연구, 여러 출처가 일치 · 중간 = 단일 출처나 분석 기사 · 일화 = 의견이나 정황. [미확인] = 원문 확인 못 함.

---

## 0. 결론 한 장

**우리 주인공의 조건**

1. **10초 안에 그릴 수 있는 둥근 실루엣.** 큰 머리, 낮고 큰 눈을 쓴다(아기 얼굴 비율). 까맣게 칠해도 알아볼 수 있어야 한다.
2. **결점 하나.** 늘 졸리다, 겁이 많다, 덜렁댄다 같은 것. 늘 밝기만 한 캐릭터는 결점 있는 캐릭터에게 졌다.
3. **최소한의 얼굴.** 입은 거의 없거나 아주 작게 한다. 감정은 자세, 몸의 늘어남과 찌그러짐, 작은 기호(💧, 💤 같은 것)로 보여 준다. 그래야 플레이어가 자기 기분을 투영한다.
4. **고유 색 하나와 표식 하나.** 이 표식이 성장 단계 내내 유지되는 '가족 표지'가 된다.
5. **매일 쌓이는 이야기.** 비운 사이 이야기가 곧 캐릭터의 서사다. 서사가 없는 캐릭터는 식었다.
6. **약간의 이상함은 괜찮지만 무해해야 한다.** 계산된 귀여움, 죄책감 유발, 위협적인 요소는 뺀다.
7. **물건을 그대로 캐릭터로 만들지 않는다.** 음식이나 물건 모티프라면 생물다운 몸과 감정을 준다.
8. **유행 화풍을 모방하지 않는다.** '대충 그린 듯한' 화풍을 따라 하기보다 고유한 설정과 감정의 핵을 남긴다.

**도트 규격(안):** 32×32 캔버스, 캐릭터 1명당 6~12색, 아주 어두운 색(검정 아님) 외곽선, 상태당 2~4프레임, Godot 정수 배율 스케일링.

---

## 1. 사랑받는 캐릭터와 그 이유

| 캐릭터 | 형태 | 성격의 고리 | 퍼진 경로 | 근거 |
| --- | --- | --- | --- | --- |
| [치이카와](https://www.nippon.com/en/in-depth/d01122/) | 작고 통통하다. 선이 몇 개뿐 | **약하고 여리다.** 먹고, 일하고, 자는 고된 일상을 버틴다 | X에 거의 매일 연재(3년간 쉰 날 약 200일). 작가는 원래 LINE 스티커 상위 작가였다 | X 팔로워 1만(2020) → 약 400만(2025). 상하이 팝업 3일 매출 800만 위안. 팬의 20~40대 비중이 가장 크고 남성도 34.9%([RealSound](https://realsound.jp/book/2025/04/post-1986807.html)) |
| [폼폼푸린·시나몬롤·포차코](https://soranews24.com/2025/07/01/sanrio-character-ranking-results-cinnamarolls-five-year-streak-broken-poll-still-goes-to-dogs/?noamp=mobile) | 둥글고 부드럽다. 연하거나 단색인 몸 | 순하고 느긋하다 | 산리오 연례 팬 투표 | 폼폼푸린이 2025·2026년 1위([산리오 2026](https://corporate.sanrio.co.jp/en/news/20260628_03.html), 투표 7,060만 표). 2025년 일본 외 14개국 전부 1위 |
| [쿠로미](https://corporate.sanrio.co.jp/en/news/20260628_03.html) | 흑백. 광대 두건과 해골 | **장난꾸러기.** 마이멜로디의 자칭 라이벌 | 같은 팬 투표 | 2025·2026년 4위로 헬로키티보다 위 |
| [헬로키티](https://en.wikipedia.org/wiki/Hello_Kitty) | 흰 고양이, 빨간 리본, **입이 없다** | 빈 얼굴. 산리오는 사람들이 자기 감정을 투영하게 하려고 입을 뺐다고 설명한다 | 상품 라이선스 | 2013년 소매 매출 약 80억 달러 |
| [스밋코구라시](https://en.wikipedia.org/wiki/Sumikko_Gurashi) | 파스텔 덩어리 모양 | **약간 부정적이다.** 구석이 편한 소심한 아이들 | 문구, 인형 | 연 약 200억 엔, 인형 800만 개(2019). 성인 팬이 많다([마이나비](https://news.mynavi.jp/article/20230529-2677181/)) |
| [구데타마](https://en.wikipedia.org/wiki/Gudetama) | 엉덩이가 보이는 흐물흐물한 노른자 | **무기력하다.** 작가가 지친 젊은 층을 모델로 했다 | Twitter(산리오 최다 팔로워) | 2019년 산리오 수익 3위 |
| [커비](https://en.wikipedia.org/wiki/Kirby_(character)) | 임시로 그린 공 모양을 그대로 썼다 | "누구나 그릴 수 있게" 단순하게 만들었다(이와타) | 게임 | 설계 의도가 공식 기록에 남아 있다 |
| [피카츄](https://comicbook.com/gaming/news/pokemon-pikachu-origin-character-design) | 찹쌀떡 모양 덩어리를 바로 도트로 그렸다. 볼 주머니는 "더 귀엽게" 하려고 추가했다 | 전기 볼 | 게임 → 애니메이션 | [미확인] 설계 일화 |
| [망그러진 곰](https://www.careet.net/934) | 삐뚤빼뚤한 선, 단순한 얼굴 | **하찮음.** "조금 망그러져도 괜찮아" | 인스타 → 카톡 이모티콘 다운로드 1위 → 팝업 | 팝업 대기 200명 이상, 굿즈 품절 |
| [잔망루피](https://gogumafarm.kr/%eb%88%84%ea%b0%80-%eb%a7%88%ec%bc%80%ed%8c%85%ec%9d%84-%eb%ac%bb%ea%b1%b0%eb%93%a0-%ea%b3%a0%ea%b0%9c%eb%a5%bc-%eb%93%a4%ec%96%b4-%ec%9e%94%eb%a7%9d%eb%a3%a8%ed%94%bc%eb%a5%bc/) | 착한 원작 루피를 밈으로 비튼 캐릭터 | 장난스럽다. 팬을 루피로 그려 주며 팬이 자기를 투영하게 했다 | 인스타, 밈 | 1년 만에 팔로워 10만, 텀블벅 8,410% 달성 |
| [춘식이](https://www.ddaily.co.kr/page/view/2025102421332364466) | 길고양이 출신 | 고구마에 집착한다. 고유 설정 하나가 있다 | 이모티콘, 협업 상품 | 춘식이우유 월 100만 개 이상 판매 |
| [오판추우사기](https://president.jp/articles/-/73928) | 분홍 토끼 | **애쓰는데 보상받지 못한다.** '불쌍해서 귀여운' 정서 | X | 팔로워 77만. '계산된 귀여움'이 밀려나는 흐름의 대표 |
| [Pusheen](https://www.dictionary.com/e/pop-culture/pusheen/) | 콩 모양 회색 고양이 | 게으르고 먹는 걸 좋아한다 | 웹툰 → 페이스북 스티커 | [미확인] 하루 스티커 1천만 회 사용 |
| [라부부](https://www.thestar.com.my/lifestyle/living/2025/06/08/part-toy-part-fashion-how-did-labubu-get-so-popular) | 뾰족한 귀와 이빨. 못생긴 귀여움 | 기묘한 뒷이야기 | 랜덤 박스, 셀럽, 가방 장식 | 팝마트 2025 매출 371억 위안(+185%)([RTÉ](https://www.rte.ie/news/business/2026/0325/1565089-shares-of-labubu-maker-pop-mart-plunge-after-results)) |

### 도트 캐릭터

| 캐릭터 | 무엇이 통했나 | 근거 |
| --- | --- | --- |
| 원작 다마고치(1996) | 화면이 32×16. 디테일이 아니라 돌보는 관계가 매력이었다 | [Hackaday](https://hackaday.com/2021/08/10/tamagotchis-everywhere) |
| 포켓몬 5세대 | 처음으로 전투 스프라이트가 늘 움직였다. 몸 부위가 따로 움직이고 눈 감은 레이어를 바꿔 끼워 싸게 깜빡임을 만들었다 | [미확인] Bulbapedia, Iwata Asks |
| 셔블 나이트 | NES 팔레트(54색)에 4~5색을 더했다. "향수만으로는 안 된다"(아티스트) | [Yacht Club](https://www.yachtclubgames.com/blog/breaking-the-nes/) |
| Cassette Beasts | 1인 디자이너가 몬스터 약 120종을 만들었다. 도트 스프라이트가 성격을 살렸다는 평가 | [미확인] Game Developer |
| Rusty's Retirement | 화면 아래 좁은 띠에서 사는 게임. 1주 만에 10만, 2025년 7월까지 55만 장 | [Wikipedia](https://en.wikipedia.org/wiki/Rusty%27s_Retirement) |
| 언더테일 | 스프라이트는 단순하다. 인기는 글과 성격에서 왔다(해석) | [Wikipedia](https://en.wikipedia.org/wiki/Papyrus_(Undertale)) |

---

## 2. 묻히거나 식은 캐릭터와 그 이유

| 사례 | 무슨 일이 있었나 | 원인 | 근거 |
| --- | --- | --- | --- |
| 키리미짱(연어 토막) | 2013년 산리오 음식 캐릭터 대회에서 구데타마를 이겼지만 곧 역전당했다. 2022년 19위 | 밝기만 하고 속이 없었다. 공감할 결점이 없었다 | [Wikipedia](https://en.wikipedia.org/wiki/Gudetama) |
| 구데타마(정점 이후) | 2025년 16위. 어느 나라에서도 5위 안에 없다 | 농담 하나에 기댄 캐릭터라 이야기가 바닥났다(해석) | [SoraNews24](https://soranews24.com/2025/07/01/sanrio-character-ranking-results-cinnamarolls-five-year-streak-broken-poll-still-goes-to-dogs/?noamp=mobile) |
| 일본 내 헬로키티 | 1990년대 말 일본 매출 1위에서 2002년 밀려났다 | NYT: 삶의 이야기가 팬을 끌어들일 만큼 매력적이지 않았다 | [Wikipedia](https://en.wikipedia.org/wiki/Hello_Kitty) |
| 바닐프티·깨봉이·클레피(포켓몬) | '성의 없는 디자인'으로 자주 거론된다 | 물건을 그대로 옮겨 생물다움이 없다 | 일화([TheGamer](https://www.thegamer.com/worst-pokemon-based-on-objects-vanillite/)) |
| 런던 올림픽 마스코트 | 조롱받았고 판매도 부진했다 | 외눈 카메라, 금속 몸. 안고 싶은 게 아니라 감시당하는 느낌 | [Wikipedia](https://en.wikipedia.org/wiki/Wenlock_and_Mandeville) |
| 니니즈(카카오) | 카카오 스스로 "오판"이라고 인정. 결국 죠르디 하나에 기댔다 | 감정 표현이 보편적이지 않았다. 군단이 아니라 강한 주인공이 필요했다 | [카카오](https://www.kakaocorp.com/page/detail/9348) |
| 카카오·라인프렌즈 | 해외 법인 철수, 영업손실 확대 | 이모티콘에 의존했고 성인용 IP가 부족했다 | [다음 2024.8](https://v.daum.net/v/20240809175301458) |
| 유루캬라(일본 지자체 마스코트) | 그랑프리 출전 1,727(2015) → 789(2019), 2020년 종료 | 모방이 범람했고 1위 자체가 목표가 됐다 | [Walkerplus](https://www.walkerplus.com/article/1007639/) |
| 라부부(거품 이후) | 리셀가 -86%, 검색지수 100 → 0(2025년 7월 → 10월). 팝마트 주가 22.5% 하락 | 희소성 투기. "여정 없는 캐릭터"라는 비판 | [아시아경제](https://www.asiae.co.kr/en/article/2025102516584250383), [CNS](https://www.citynewsservice.cn/news/From-boom-to-bust-Labubu-tumbles-on-resale-market-as-hype-fades-ekdqbzom) |
| 도트 게임 전반 | Steam에서 2년간 6,422개 출시, 리뷰 500개 이상은 약 5% | NES·SNES 모방의 비슷비슷한 느낌, 섞인 픽셀 크기, 탁한 팔레트 | [OP Game Marketing](https://opgamemarketing.substack.com/p/so-youre-making-a-pixel-art-game) |

---

## 3. 원칙

| # | 원칙 | 증거 | 근거 |
| --- | --- | --- | --- |
| C1 | **아기 얼굴 비율:** 큰 머리, 둥근 얼굴, 높은 이마, 크고 낮은 눈 | 강함 | 아기 같은 특징이 강할수록 더 귀엽고 돌보고 싶어진다([Nittono 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3458879)) |
| C2 | **10초 안에 그릴 수 있는 실루엣** | 중간 | 커비, 피카츄, Pusheen, 스밋코, 치이카와. 팬아트와 스티커가 가능해진다 |
| C3 | **공감되는 결점 하나** | 중간~강함 | 치이카와(약함), 구데타마(무기력), 스밋코(소심), 망곰(하찮음). 키리미짱은 결점이 없어서 졌다 |
| C4 | **최소한의 얼굴로 투영을 끌어낸다** | 중간 | 헬로키티의 입. LINE에서는 텍스트 없는 스티커가 이겼다([LY Corp](https://www.lycorp.co.jp/ja/story/20231218/linestamp.html)) |
| C5 | **매일 쌓이는 이야기** | 중간 | 치이카와는 거의 매일 연재했고, 헬로키티와 라부부는 서사 부족으로 식었다 |
| C6 | **귀여운 겉모습 + 현실의 고단함** | 중간 | 치이카와의 노동, 죠르디의 취준생 설정 |
| C7 | **약간의 이상함은 되지만 무해할 것** | 중간 | 구데타마의 엉덩이는 됐고, 올림픽 마스코트의 카메라 눈은 안 됐다 |
| C8 | **물건을 그대로 캐릭터로 만들지 않는다** | 일화 | 바닐프티와 깨봉이는 비판받았다. 구데타마는 노른자에 태도가 있다 |
| C9 | **고유 색 하나와 표식 하나** | 일화 | 키티의 리본, 쿠로미의 흑백, 춘식이의 고구마 |
| C10 | **순하고 느긋한 성격이 오래 간다.** 독설과 밈은 양념으로만 | 중간 | 산리오 상위권 |
| C11 | **주인공 한 명에 집중** | 중간 | 니니즈 → 죠르디 |
| C12 | **유행 모방이나 희소성에 기대지 않는다** | 강함 | 유루캬라, 라부부 |
| C13 | **지역별로 따로 테스트한다** | 강함 | 쵸코캣은 미국·영국 2위인데 전체 24위였다 |

---

## 4. 도트 규격(안)

| 항목 | 규격 | 이유 |
| --- | --- | --- |
| 캔버스 | **32×32**(모든 성장 단계 공통). 아기는 16~20px만 차지하고 어른이 캔버스를 채운다 | 32px부터 2×2 눈에 하이라이트를 넣을 수 있어 표정이 된다. 16px는 감정 폭이 너무 좁다([pixnote](https://pixnote.net/en/learn/character)) |
| 팔레트 | 캐릭터당 6~12색. 부위당 2~3단(기본·그림자·하이라이트). 게임 전체는 32~64색 마스터 팔레트를 공유 | [Lospec Resurrect 64](https://lospec.com/palette-list/resurrect-64), Endesga 32 |
| 외곽선 | **아주 어두운 유색**(순수 검정은 안 씀). 안쪽은 필요한 곳에만 선을 넣는다 | 순수 검정은 구멍처럼 보인다. 데스크톱 모드는 배경을 알 수 없어서 외곽선이 꼭 필요하다([Lospec](https://lospec.com/articles/pixel-art-outlines)) |
| 애니메이션 | 대기 동작(숨쉬기) 2~4프레임, 1px 움직임. 깜빡임은 눈 레이어 교체. 걷기 4프레임. 먹기·기쁨·슬픔·잠 각 2~4프레임. 프레임당 100~150ms | [pixnote](https://pixnote.net/en/learn/character), 포켓몬 5세대 방식 |
| Godot 설정 | 텍스처 필터 Nearest, 스케일 모드 integer, 기준 해상도 640×360 | [Godot 문서](https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html), [GDQuest](https://www.gdquest.com/library/pixel_art_setup_godot4/) |

**성장 가족 규칙**
1. 모든 형태가 같은 눈 디자인과 표식 하나를 유지한다.
2. 몸의 기본 색 계열은 유지하고, 분기는 강조색과 실루엣으로 가른다.
3. 어른 분기는 까맣게 칠해도 서로 구분되어야 한다.
4. 단계가 오를수록 크기와 디테일이 늘어난다.

**흔한 실패:** 크기가 다른 픽셀이 섞이는 것(정수 배율이 아니거나 에셋 크기가 섞일 때), 탁한 팔레트, 애니메이션하기에 너무 많은 디테일, NES 그대로의 모방([mixels](https://yari-pixels.github.io/Articles/mixels.html)).

---

## 5. 다음 단계

1. 위 원칙으로 주인공 시안 3종을 도트로 만든다(밝은 배경, 어두운 배경, 복잡한 배경에서 비교).
2. 고른 시안으로 표정 5종(기본, 기쁨, 졸림, 삐짐, 놀람)과 대기 애니메이션을 만든다.
3. 실루엣 테스트(까맣게 칠하기)와 폰 실제 크기 테스트를 한다.
