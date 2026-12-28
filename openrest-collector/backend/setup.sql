-- Run once in a NEW Supabase project SQL Editor. Team-only pilot; disable public signups.
begin;
create table public.openrest_observations (
 id uuid primary key,
 collector_id uuid not null references auth.users(id),
 observation jsonb not null,
 photo_paths text[] not null,
 review_status text not null default 'pending' check (review_status in ('pending','approved','rejected')),
 reviewed_at timestamptz,
 received_at timestamptz not null default now(),
 constraint valid_observation check (
   jsonb_typeof(observation)='object' and octet_length(observation::text)<=16000
   and observation ?& array['id','latitude','longitude','facility_type','observed_at','consent_version','consent_at','verification_status','free_access']
   and (observation->>'id')=id::text
   and jsonb_typeof(observation->'latitude')='number' and (observation->>'latitude')::numeric between -90 and 90
   and jsonb_typeof(observation->'longitude')='number' and (observation->>'longitude')::numeric between -180 and 180
   and observation->>'facility_type' in ('bench','shelter','parklet','bus_stop','indoor','picnic','other')
   and observation->>'free_access' in ('yes','no','unknown')
   and observation->>'verification_status'='pending' and observation->>'consent_version'='1.0'
   and cardinality(photo_paths) between 1 and 3
   and photo_paths[1]=collector_id::text||'/'||id::text||'/1.jpg'
   and (cardinality(photo_paths)<2 or photo_paths[2]=collector_id::text||'/'||id::text||'/2.jpg')
   and (cardinality(photo_paths)<3 or photo_paths[3]=collector_id::text||'/'||id::text||'/3.jpg')
 )
);
alter table public.openrest_observations enable row level security;
revoke all on public.openrest_observations from anon, authenticated;
grant select on public.openrest_observations to authenticated;
grant insert (id,collector_id,observation,photo_paths) on public.openrest_observations to authenticated;
create policy "collector reads own observations" on public.openrest_observations for select to authenticated using (collector_id=(select auth.uid()));
create policy "collector inserts own pending observations" on public.openrest_observations for insert to authenticated with check (collector_id=(select auth.uid()) and review_status='pending' and reviewed_at is null);
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types) values('openrest-photos','openrest-photos',false,5242880,array['image/jpeg']);
create policy "collector uploads own photos" on storage.objects for insert to authenticated with check (bucket_id='openrest-photos' and (storage.foldername(name))[1]=(select auth.uid())::text and name ~ '^[0-9a-f-]{36}/[0-9a-f-]{36}/[1-3]\.jpg$');
create policy "collector reads own photos" on storage.objects for select to authenticated using (bucket_id='openrest-photos' and (storage.foldername(name))[1]=(select auth.uid())::text);
-- No contributor update/delete policies. Admin reviews via dashboard; no public read.
commit;
