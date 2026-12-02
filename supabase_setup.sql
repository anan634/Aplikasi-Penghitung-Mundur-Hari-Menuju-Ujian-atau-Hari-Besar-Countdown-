create table if not exists public.countdown_events (
    id text primary key,
    name text not null,
    category text not null,
    target_at timestamptz not null,
    created_at timestamptz not null
);
