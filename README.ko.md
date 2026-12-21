# FastAPI를 Kamal로 배포하기

[English](README.md) · 한국어

FastAPI 프로젝트를 만들고 로컬 컨테이너에서 테스트한 다음 EC2나 VPS 한 대에 배포하는 스킬입니다. Kamal이 로컬 Docker 레지스트리를 SSH로 연결하므로 별도 레지스트리 계정 없이 이미지를 보낼 수 있습니다.

## 스킬 설치

```sh
npx skills add robfold/fastapi-kamal
```

사용할 코딩 에이전트와 설치 범위를 선택합니다. Codex에서는 프로젝트를 만들 폴더에서 이렇게 요청하세요.

> $fastapi-kamal orders-api를 만들고 앱과 컨테이너를 검사해 줘. 배포는 하지 마.

기존 앱에는 진입점과 포트, 상태 확인 경로, 배포 파일부터 비교해 달라고 요청하세요. 생성기는 Git 메타데이터 외에 파일이 있는 폴더에 쓰지 않습니다.

## 에이전트 없이 써 보기

Git, Python 3.9 이상, [uv](https://docs.astral.sh/uv/)가 필요합니다. 컨테이너 검사에는 Docker를 사용합니다. 다음 명령은 서버를 변경하지 않습니다.

```sh
git clone https://github.com/robfold/fastapi-kamal.git
python3 fastapi-kamal/skills/fastapi-kamal/scripts/scaffold.py orders-api
cd orders-api
bin/check
bin/smoke
```

앱은 Python 3.13과 버전을 고정한 패키지를 씁니다. `app/main.py`에 API를 추가하세요. 컨테이너는 UID 10001로 실행됩니다. 검사할 때는 포트를 공개하지 않고 컨테이너 안에서 `/health`와 `/`의 HTTP 200, `/docs`의 HTTP 404를 확인합니다.

## 서버에 배포하기

Linux 서버 한 대에 Docker를 준비하고 SSH 키로 접속할 수 있게 설정하세요. SSH 주소로 IPv4나 전체 호스트명을 받습니다. Tailscale은 선택 사항입니다. 공개 도메인은 서버를 가리켜야 합니다. 배포 컴퓨터에는 Ruby, Kamal 2.12, Docker와 Buildx, curl을 준비하세요.

외부 웹 요청은 80·443번 포트로 받습니다. SSH는 관리망에서만 연결하고 원격 포트 전달을 허용하세요. 앱의 8000번과 레지스트리의 5555번은 외부로 열지 않습니다. 자세한 내용은 [서버 준비와 복구 방법](skills/fastapi-kamal/assets/template/README.md)에 있습니다.

| 명령 | 하는 일 |
| --- | --- |
| `bin/configure` | 서비스명, SSH 주소, 공개 도메인을 입력받아 Git에서 제외한 파일에 저장합니다. 기본값은 `amd64`와 `ubuntu`입니다. |
| `bin/check` | 앱 테스트를 실행합니다. 대상이 있으면 Kamal 설정도 검사합니다. |
| `bin/deploy setup` | 서버에 처음 배포합니다. 독립 Git 저장소에서 앱을 커밋하고 미커밋 변경이 없는지 확인하세요. |
| `bin/deploy` | 새 버전을 배포하고 공개 HTTPS 주소로 상태를 확인합니다. |

아키텍처나 SSH 사용자명이 다르면 대화형 설정 대신 `bin/configure orders-api "$SSH_HOST" "$PUBLIC_DOMAIN" arm64 deploy`처럼 지정하세요. 배포 전에 `.kamal/target.yml`을 확인하세요. 서버 생성, DNS 변경, 비밀 값 등록은 자동으로 실행하지 않습니다.

공개 주소 검사에 실패해도 이미 트래픽이 전환됐을 수 있습니다. 재시도 전에 실행 중인 버전과 로그, DNS, 인증서를 확인하세요. 자동으로 이전 버전으로 돌아가지는 않습니다.

[에이전트 사용 지침](skills/fastapi-kamal/SKILL.md) · [MIT 라이선스](LICENSE)
