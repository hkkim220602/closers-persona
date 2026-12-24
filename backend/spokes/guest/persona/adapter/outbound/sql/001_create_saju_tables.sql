-- 001. 사주 테이블 2개 만들기: saju_inputs(입력), saju_results(결과)
-- 중간에 오류가 나면 전체가 취소되도록 begin ~ commit 으로 묶었다.
begin;

create table public.saju_inputs (
  input_id      uuid        primary key default gen_random_uuid(),
  user_id       uuid        references auth.users (id) on delete cascade, -- 비회원이면 비움
  name          varchar(50),
  birth_date    varchar(10) not null    -- 사용자가 입력한 원본 (예: 1990-02-30)
    check (birth_date ~ '^[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$'),
  birth_time    time,                   -- 모르면 비움 (0시로 채우지 말 것)
  calendar_type varchar(10) not null check (calendar_type in ('solar', 'lunar')),
  gender        varchar(10) not null check (gender in ('male', 'female')),
  is_leap_month boolean     not null default false,
  created_at    timestamptz not null default now(),
  check (calendar_type = 'lunar' or not is_leap_month)  -- 윤달은 음력에만 있다
);

create table public.saju_results (
  result_id           uuid        primary key default gen_random_uuid(),
  input_id            uuid        not null references public.saju_inputs (input_id) on delete cascade,
  solar_birth_date    date        not null,  -- 양력으로 변환된 생년월일
  year_pillar         varchar(10) not null,  -- 연주
  month_pillar        varchar(10) not null,  -- 월주
  day_pillar          varchar(10) not null,  -- 일주
  hour_pillar         varchar(10),           -- 시주 (출생시간을 모르면 비움)
  five_elements       jsonb,                 -- 오행 분석
  ten_gods            jsonb,                 -- 십성 분석
  major_fortune       jsonb,                 -- 대운 분석
  interpretation      text,                  -- 종합 사주 해석
  calculation_version varchar(30) not null,  -- 계산 알고리즘 버전
  created_at          timestamptz not null default now()
);

-- 회원별 입력, 입력별 결과를 빨리 찾기 위한 인덱스
create index saju_inputs_user_id_idx   on public.saju_inputs (user_id);
create index saju_results_input_id_idx on public.saju_results (input_id);

-- 보안: 브라우저의 직접 접근을 막고 백엔드 서버(service_role)만 사용한다.
alter table public.saju_inputs  enable row level security;
alter table public.saju_results enable row level security;
revoke all on public.saju_inputs, public.saju_results from anon, authenticated;
grant select, insert, update, delete on public.saju_inputs, public.saju_results to service_role;

commit;
