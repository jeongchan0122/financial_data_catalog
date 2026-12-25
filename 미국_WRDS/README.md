# 미국 데이터 (WRDS: CRSP·Compustat, Fama-French)

미국 주식의 주가·재무·팩터 데이터입니다. **WRDS**(Wharton Research Data Services)에서 받은 CRSP·Compustat는 라이선스 데이터라 원본은 이 저장소에 없습니다. Fama-French 팩터는 Kenneth French 교수 웹사이트에 공개된 데이터입니다.

## 파일

### CRSP (주가)

| 파일 | 내용 | 주기 | 기간 |
|---|---|---|---|
| crsp_msf | 종목별 월 수익률(ret: 배당 포함, retx: 배당 제외), 가격(prc), 발행주식수(shrout), 거래량(vol), 수정계수(cfacpr·cfacshr) | 월 | 1962-01 \~ 2024-12 |
| daily/dsf_연도 | 종목별 일간 수익률, 종가, 시가, 고가(askhi), 저가(bidlo), 거래량, 발행주식수 (연도별 parquet) | 일 | 1962 \~ 2024 |
| crsp_msi, daily/dsi | 시장 수익률: 가치가중(vwretd), 동일가중(ewretd), S&P 500(sprtrn) | 월·일 | 1962 \~ 2024 |
| crsp_msenames | 종목 정보 이력: 주식 종류(shrcd), 거래소(exchcd), 산업(siccd), 티커, 회사명 | - | - |
| crsp_msedelist | 상장폐지일, 상장폐지 수익률(dlret), 상장폐지 사유(dlstcd) | - | - |
| crsp_ncusip | 종목 식별번호(permno)와 CUSIP 연결표 (Compustat과 합칠 때 씀) | - | - |

### Compustat (재무)

| 파일 | 내용 | 주기 | 기간 |
|---|---|---|---|
| comp_funda | 연간 재무제표 56개 항목: 자산(at), 부채(lt), 자본(seq·ceq), 매출(sale), 매출원가(cogs), 판관비(xsga), 이익(ib·ni·oiadp), 영업현금흐름(oancf), 설비투자(capx), 배당, 자사주 매입 등 | 연 | 1950 \~ 2025 |
| comp_fundq | 분기 재무제표와 **실적 발표일(rdq)** | 분기 | 1961 \~ 2025 |
| firm_ratio | WRDS 재무비율: B/M, P/E, P/S, EV/EBITDA, 배당수익률, ROE, ROA, 매출총이익률, 발생액, 부채비율, Fama-French 산업분류 등 | 월 | 1970 \~ 2025 |

### Fama-French 팩터

| 파일 | 내용 | 주기 | 기간 |
|---|---|---|---|
| ff_factors_monthly / daily | 시장초과수익(mktrf), SMB, HML, 무위험수익률(rf), 모멘텀(umd) | 월·일 | 월 1962\~2025-12, 일 1926-07\~2026-10 |
| ff_fivefactors_monthly / daily | 위 + 수익성(RMW), 투자(CMA) | 월·일 | 같음 |

## 개념

- **CRSP**: 미국 상장 주식의 가격·수익률 표준 데이터베이스. 학계 실증 연구의 기본입니다.
- **Compustat**: 미국 기업 재무제표 표준 데이터베이스.
- **permno / gvkey**: CRSP의 종목 번호 / Compustat의 기업 번호. 두 데이터를 합칠 때 연결표가 필요합니다.
- **shrcd 10·11**: 보통주. 팩터 연구는 보통 보통주만 씁니다(ETF·ADR·REIT 제외).
- **exchcd 1·2·3**: NYSE·AMEX·NASDAQ.
- **RMW / CMA**: 이익률이 높은 기업 − 낮은 기업 / 투자를 적게 하는 기업 − 많이 하는 기업 수익률.

## 분석할 때 주의할 점

- **수익률 단위가 한국 데이터와 다릅니다.** CRSP·Fama-French는 **소수**(0.0123 = 1.23%), 한국 DataGuide는 **%**(1.23)입니다.
- **CRSP 가격이 음수**인 경우가 있습니다. 그날 거래가 없어 매수·매도 호가의 중간값을 쓴 표시입니다. 절댓값을 쓰세요.
- **상장폐지 수익률(dlret)을 합쳐야** 생존 편향이 없습니다. 상장폐지된 달의 수익률에 dlret을 반영하세요.
- 재무제표는 **rdq(실적 발표일) 이후**에 써야 합니다. 연간 데이터는 발표일이 없어서 흔히 결산 후 6개월 늦춰 씁니다(Fama-French 방식).
- daily/dsf_2025는 비어 있습니다(받을 때 CRSP에 2025년이 아직 반영되지 않았음). 일간 주가는 2024년까지입니다.
- 일간 Fama-French(1926\~2026-10)가 월간(1962\~2025-12)보다 깁니다. 받은 곳이 다르기 때문입니다(월간은 WRDS, 일간은 French 웹사이트).
