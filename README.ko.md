# Sysruna / cellvane

격자 단위 시공간 날씨·예보·지오코딩 및 위치 감사 로그를 제공하는 독립 HTTP/MCP 엔진(`:8801`)입니다.

[English README](./README.md) · [`llms.txt`](./llms.txt) · [`llms-full.txt`](./llms-full.txt) · [서비스 매니페스트](./manifest/sysruna-service.json) · [쇼케이스](https://www.sysruna.com/oss/cellvane?lang=ko)

## 핵심 기능
- 격자 기반 기상 예보, 지오코딩 및 경로 텔레메트리 API
- 읽기 전용 경량 컨테이너(`:8801`) 및 Stateless MCP `2026-07-28`
- 바이트 잠금 `v0.2.2` 공통 계약 및 위치 감사 로그

## 빠른 시작
```bash
git clone https://github.com/Sysruna/cellvane.git
```

## 생태계 호환성 및 라이선스
- **독립 실행 우선**: 다른 모듈 없이 단독으로 설치·실행·검증할 수 있습니다.
- **공통 계약**: Draft 2020-12 JSON Schema(`v0.2.2` 바이트 잠금) 및 RFC 9457 Problem Details 준수.
- **MSA 오케스트레이션**: [`Sysruna/ereon`](https://github.com/Sysruna/ereon) 뒤에 표준 HTTP/MCP 인터페이스로 연결됩니다.
- **라이선스 및 기여**: `Apache-2.0` (`git commit -s` DCO 1.1 서명 필수). 보안 제보: [`SECURITY.md`](./SECURITY.md) / `space@sysruna.com`.
