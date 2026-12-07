---
name: too-many-papers-toki
description: Too Many Papers-Toki(줄여서 TMP). 논문(PDF/TXT/DOCX)을 토끼가 설명해 주는 비주얼노벨(갈게임) HTML로 만든다. "TMP", "TMP로 만들어줘", "Too Many Papers", "논문을 갈게임으로", "이 논문 토끼가 설명해줘" 같은 요청에 사용. 강의자료(PPT 등)는 too-many-lectures-toki(TML)를 쓴다.
---

# Too Many Papers-Toki (TMP)

제작: **SilveryJune**. 만든 게임의 시작·엔딩 화면에 "made by SilveryJune"가 표시된다. 이 표시는 지우거나 바꾸지 않는다.

사용자가 "TMP"라고만 해도 이 스킬을 쓴다. 첨부된 논문이 없으면 논문 파일을 첨부해 달라고 한 줄로 요청한다.

논문 하나를 5~10분짜리 비주얼노벨로 만든다. 캐릭터가 대화로 설명하고, 칠판에 수식을 쓰고, 섹션마다 퀴즈를 내고, 정답/오답에 따라 반응한다. 결과물은 단일 HTML 파일 하나다.

## 절차

빨리 끝내는 게 중요하다. 아래 순서만 따르고, 여기 없는 단계(다른 스킬 읽기, 브라우저 스크린샷 확인, 대본 여러 번 고쳐 쓰기)는 하지 않는다.

1. **논문 읽기 (한 번만).** PDF는 `pdftotext -layout paper.pdf -` 로 텍스트만 뽑아 한 번 읽는다(pdftotext가 없으면 `pypdf`로 추출). 페이지 이미지는 수식이 깨져서 꼭 필요할 때만 그 페이지만 본다. 읽으면서 바로 메모한다.
   - 한 문장 요약, 연구 질문, 기존 방법의 한계
   - 핵심 아이디어와 핵심 수식 1~3개
   - 주요 결과 수치(표/그림 번호, 섹션과 함께)
   - 저자가 밝힌 한계
2. **캐릭터.** 기본 캐릭터는 `config.json`의 `character`에 적힌 것이다(지금은 토끼, `characters/tokki.md`). 그 파일의 말투·표정 규칙을 따른다. 사용자가 다른 캐릭터를 말하면 이름·말투만 반영한다.
3. **대본 쓰기 (한 번에).** 메모만 보고 `script.json`을 Write 한 번으로 쓴다. 원문을 다시 처음부터 읽지 않는다.
4. **검증 (메모 대조).** 대본의 수치·수식·퀴즈 정답을 1단계 메모와 대조한다. 메모에 없는 수치는 지우거나 원문에서 그 부분만 찾아 확인한다.
5. **빌드.**
   ```
   python3 scripts/build.py script.json out.html [--sprites 이미지폴더] [--name 캐릭터이름]
   ```
   캐릭터 그림·이름·음성 기본값은 `config.json`에서 자동으로 읽는다. 옵션은 그걸 이번 빌드에만 바꿀 때 쓴다.
   검증 오류가 나면 메시지에 나온 줄만 고치고 다시 빌드한다.
6. **음성 굽기 (config의 `tts.provider`가 `fish`일 때).**
   - 먼저 접속 확인: `curl -s -o /dev/null -w "%{http_code}" https://api.fish.audio/v1/tts -X POST` → 401/403/422 등 숫자가 나오면 접속 가능, 000이나 프록시 거부면 불가.
   - **접속 가능**: 사용자에게 Fish Audio API 키를 한 번 물어본다(키는 fish.audio → 개발자 → Create API key에서 만든다고 안내). 물어볼 때 요금도 같이 안내한다:
     - 이번 대본에서 음성으로 보낼 글자 수와 바이트 수를 먼저 계산해서 알려준다: `python3 scripts/bake_fish.py script.json --estimate`
     - "기본은 무료 모델(s3-pro-free)이라 0원이에요. 무료 한도를 넘으면 그때 유료로 할지 따로 물어볼게요. 유료로 하면 이번 편은 약 ○원이에요(100만 바이트당 15달러 기준)."
     - 키는 무료여도 본인 확인용으로 필요하다고 덧붙인다. 받은 키로
     `FISH_API_KEY=키 python3 scripts/bake_fish.py script.json script_voiced.json` → `python3 scripts/build.py script_voiced.json out.html` 로 다시 빌드한다. 키는 파일·HTML·메모리에 저장하지 않는다. 같은 대화에서 다시 만들 땐 키를 다시 묻지 않는다.
   - **접속 불가**: 굽지 않고 넘어간다. 전달할 때 한 줄로 "Fish 음성을 넣으려면 Claude 설정 → 기능(Capabilities)에서 허용 도메인에 api.fish.audio를 추가하고 다시 요청하세요(유료 개인 요금제는 본인이, Team/Enterprise는 관리자가 설정)"라고 알려준다. 그 전까지는 브라우저 음성으로 재생된다.
   - 키를 물어보기 전에 게임은 먼저 완성해서 보내 둔다(음성 없는 버전). 음성 버전은 그다음에 다시 보낸다.
7. **전달.** HTML 파일을 보낸다. 음성을 구웠으면 그 버전을 보낸다. 보낼 때 이 안내를 한국어로 꼭 덧붙인다:
   "Claude 화면 안 미리보기에서는 소리가 안 날 수 있어요. 파일을 **다운로드**한 뒤 더블클릭해서 **Chrome이나 Edge**로 열어 주세요."  사용자가 공유용을 원할 때만 아티팩트로 게시한다. 사용자가 준 캐릭터 이미지를 넣은 빌드는 파일로만 보낸다.

## 대본 작성 규칙

- 분량: 장면 4~6개, 대사 총 30~50줄, 퀴즈 3~4개. 대사 한 줄은 140자 이하(빌드가 검사). 사용자가 더 길게 원할 때만 늘린다.
- 장면 순서 기본형: 도입(왜 이 논문?) → 배경/문제 → 핵심 아이디어 → 방법 디테일 → 실험 결과 → 한계와 의의 → 정리.
- 퀴즈 보기는 플레이할 때 순서가 자동으로 섞인다. 그래도 `answer` 위치는 퀴즈마다 고르게 바꿔 쓴다. 반응·해설에서 "첫 번째", "2번", "위에서" 같은 **위치로 보기를 가리키지 말고 보기 내용으로** 말한다(빌드가 검사).
- **질문(faq)**: 각 장면에 `"faq"`를 2~4개 넣는다. 그 장면을 듣고 학생이 실제로 물어볼 법한 질문(용어 뜻, "왜 그런 거야?", "그럼 ~하면 어떻게 돼?", 헷갈리는 개념 차이)과 토끼의 답이다. 답은 캐릭터 말투로 220자 이하, 일상 비유를 써도 되지만 자료에 근거하고 `source`를 단다. 자료에 없는 내용이면 "자료 밖 이야기인데"라고 밝힌다. 플레이어의 [질문] 버튼에서 장면별로 보이고, 음성 굽기에도 포함된다.
- 캐릭터 파일의 `입버릇` 규칙(감탄사·상황·표정·빈도)을 지킨다.
- 비유는 누구나 아는 일상 예시만 쓴다(캐릭터 파일 참고). 운영체제 같은 전공 비유는 쓰지 않는다. 다만 강의·논문 주제 자체가 그 분야면 주제 설명은 당연히 그 용어로 한다.
- 비유는 한 번 쓰면 바로 논문의 실제 정의로 돌아온다. 비유만 남기지 않는다.
- 여러 줄 수식은 `$$\begin{aligned} a &= b \\ c &= d \end{aligned}$$`처럼 환경 안에서 줄을 바꾼다(`$$` 안에서 `\\`만 쓰면 줄바꿈이 무시된다). 식과 설명을 섞을 땐 수식을 줄마다 따로 `$...$`로 쓰고 칠판 줄바꿈(엔터)을 쓴다.
- 수식은 대사에 넣지 말고 `board`에 쓴다(KaTeX, `$...$`/`$$...$$`). 대사에선 "칠판 봐" 식으로 가리킨다.
- 수치·주장이 나오는 대사와 모든 퀴즈에는 `source`(예: "§3, p.3", "Table 1")를 단다.
- 퀴즈 오답 선택지는 그럴듯한 오개념으로 만든다. `wrong.text`는 삐친 반응 + 힌트, `explain`은 정답 근거.
- 논문에 없는 내용은 만들지 않는다. 배경지식을 덧붙일 땐 "논문 밖 이야기인데"라고 밝힌다.
- 언어는 사용자 언어(기본 한국어). 용어는 처음 나올 때 괄호로 원어 병기(예: 적대적 예제(adversarial example)). 괄호 속 영어는 음성에서 자동으로 빠진다.
- 대사에 수식 기호를 직접 쓰지 않는다. 수식은 칠판에만 쓰고, 대사는 말로 읽어도 자연스럽게 쓴다.

## 스키마

```json
{
  "meta": {
    "id": "fgsm-2015",
    "title": "게임 제목",
    "lang": "ko",
    "paper": {"title": "...", "authors": "...", "venue": "...", "year": 2015}
  },
  "characters": {"tokki": {"name": "토끼"}},
  "scenes": [
    {
      "title": "장면 제목",
      "background": "classroom | library | night | lab",
      "faq": [{"q": "학생이 물어볼 질문", "a": "토끼의 답 (220자 이하)", "expr": "think", "source": "출처"}],
      "lines": [
        {"type": "say", "speaker": "tokki", "expr": "normal", "text": "대사", "board": "칠판 내용 (선택, 빈 문자열이면 지움)", "source": "§2 (선택)"},
        {"type": "narrate", "text": "지문"},
        {"type": "board", "content": "칠판만 바꿀 때"},
        {"type": "quiz", "speaker": "tokki", "question": "...", "choices": ["A","B","C"], "answer": 1,
         "correct": {"expr": "happy", "text": "정답 반응"},
         "wrong": {"expr": "pout", "text": "오답 반응 + 힌트"},
         "explain": "정답 근거 한두 문장", "source": "§3"}
      ]
    }
  ],
  "summary": {"takeaways": ["핵심 3~5개"]}
}
```

표정(`expr`): `normal`, `happy`, `think`, `surprised`, `pout`, `nod`. `board`를 생략하면 이전 칠판이 유지된다.

## 설정 파일 (config.json)

```json
{
  "character": {"id": "tokki", "name": "토끼", "sprites": "assets/sprites/tokki", "persona": "characters/tokki.md"},
  "tts": {"provider": "fish", "reference_id": "<fish.audio 음성 ID>", "model": "s3-pro-free", "speed": 1.0}
}
```

- 사용자가 이 파일을 직접 고쳐 쓴다. 바꾸라는 요청이 없으면 그대로 둔다.
- `tts.provider`: `fish`(Fish Audio) 또는 `browser`(브라우저 음성). API 키는 절대 이 파일이나 HTML에 넣지 않는다.
- `tts.model`: 기본 `s3-pro-free`(무료, 공정 사용 한도 있음). 목소리는 `reference_id`가 정하므로 모델을 바꿔도 목소리는 같다. 무료 모델에서 한도 초과(429 등)로 굽기가 실패하면 유료 모델로 자동 전환하지 말고, 사용자에게 "무료 한도를 넘었어요. 유료(`s3-pro`)로 구울까요? 이번 편은 약 ○원이에요."(○는 `--estimate` 결과로 채운다)라고 묻는다. 동의하면 `--model s3-pro`로 다시 굽는다.

## 캐릭터 이미지

- 표정 이름으로 된 파일(`normal`, `happy`, `think`, `surprised`, `pout`, `nod` + `.png/.jpg/.svg/.webp`)을 `config.json`의 `sprites` 폴더에 넣는다. 없는 표정은 `normal`로 보인다. 배경이 있는 그림은 카드형으로 자동 표시된다.
- 플레이어의 [설정] 메뉴에서도 표정별 이미지를 바꿀 수 있다(그 브라우저에만 저장).
- 기존 작품의 캐릭터를 Claude가 새로 그리지는 않는다. 사용자가 넣은 그림만 쓴다.

## 음성 (Fish Audio)

브라우저는 웹페이지에서 api.fish.audio로 직접 요청하는 걸 막는다(CORS, "Failed to fetch"). 그래서 기본은 **Claude가 절차 6단계에서 음성을 구워 HTML에 넣는 것**이다. 이러면 받는 사람은 HTML을 더블클릭만 하면 된다.

Claude 쪽에서 api.fish.audio 접속이 막혀 있고 사용자가 직접 PC에서 하고 싶어 할 때만 아래를 안내한다.

1. **실시간 (serve.py)**: 사용자 PC에서
   ```
   set FISH_API_KEY=키        (Mac/Linux: export FISH_API_KEY=키)
   python scripts/serve.py 게임.html
   ```
   브라우저가 http://localhost:8765 로 열리고, 음성 요청은 이 중계 서버가 키를 붙여 Fish Audio로 보낸다. 키는 브라우저나 HTML에 들어가지 않는다.
2. **미리 굽기 (bake_fish.py)**:
   ```
   python scripts/bake_fish.py script.json script_voiced.json
   python scripts/build.py script_voiced.json 게임.html
   ```
   mp3가 HTML 안에 들어가서 키·서버 없이 더블클릭만으로 재생된다.

이 방법을 안내할 땐 `script.json`도 같이 보낸다. 아무 방법도 안 쓰면 브라우저 음성으로 읽는다.

## 플레이어 기능

클릭/스페이스로 진행, ◀ 버튼·← 키로 이전 대사, 로그에서 대사를 눌러 그 장면으로 이동, [질문] 버튼(장면별 준비된 질문 + Claude에게 직접 묻기), 퀴즈 보기 순서 자동 섞기, 타자 효과, 표정 전환, 칠판(KaTeX), 퀴즈 분기와 점수, 대화 로그, 자동 진행, 자동 저장/이어하기, 엔딩에서 핵심 정리.

음성: Fish Audio(위 참고)가 우선이고, 없으면 브라우저 TTS를 쓴다. 브라우저 TTS는 가장 자연스러운 한국어 음성(Natural/Neural/Google)을 자동으로 고르고, 음높이는 기본값, [설정]에서 목소리와 속도를 바꿀 수 있다. 읽을 때 수식, 괄호 속 원어, 기호(→, ×, ~)는 빼거나 말로 바꾼다.
