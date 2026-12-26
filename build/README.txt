프레임 코리아 만들기 안내

페이지(HTML)를 직접 고치지 마세요. 다음에 만들 때 사라집니다. 아래 파일을 고친 뒤 다시 만듭니다.

  python3 build/build.py            모든 페이지, sitemap, sw.js, llms.txt 만들기
  node build/og.js                  공유 이미지(assets/og). playwright 필요
  python3 build/photos.py           새 위키미디어 사진 내려받기. Pillow 필요
  python3 build/fonts.py ...        글자를 추가했을 때 글꼴 다시 줄이기(파일 안 설명 참고)
  python3 build/check.py            링크, 제목, 태그 점검

content/spots/*.txt    스팟 글. m: 이름|테마|지역|도시|위도|경도|좋은 달|시간|걷기|사람|구도
                       u 공식 누리집, i 소개, s 서는 자리, l 빛, y 계절, t 휴대폰|카메라, f 실패|해결, r 규칙, w 흐린 날, q 질문|답
content/photos.txt     사진 출처: 주소|위키미디어 파일|찍은 사람|이용 조건
content/visited.txt    직접 가 본 스팟의 주소를 한 줄에 하나씩 적으면 '직접 방문'으로 표시됨
content/guides-*.txt   가이드, combos.txt 지역×테마 글, courses.txt 코스, calendar.txt 달력, glossary.txt 용어, legal.txt 소개·약관
static/                화면 모양(style.css), 동작(script.js), 오프라인(sw.js)
base.json              원래 제목과 h1. 바꾸지 않는다
dates.json             글이 실제로 바뀐 날. 자동으로 기록된다

내가 찍은 사진 넣기: photos/<스팟주소>.jpg 로 넣고 build.py 를 돌리면 먼저 쓰인다. 찍은 사람은 photos/<스팟주소>.txt 에 적는다.
