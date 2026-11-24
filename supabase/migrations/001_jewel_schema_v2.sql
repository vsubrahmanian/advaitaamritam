-- WARNING: This schema is for context only and is not meant to be run.
-- Table order and constraints may not be valid for execution.

CREATE TABLE public.jewel (
  id uuid NOT NULL DEFAULT gen_random_uuid(),
  created_at timestamp with time zone NOT NULL,
  publish_date text,
  title text,
  original text,
  transliteration text,
  translation text,
  author_speaker text,
  source text,
  source_reference text,
  theme text,
  reflection text,
  contemplation text,
  image_prompt text,
  image_url text,
  status text NOT NULL DEFAULT 'draft'::text CHECK (status = ANY (ARRAY['draft'::text, 'review'::text, 'approved'::text, 'published'::text, 'rejected'::text])),
  source_verified boolean NOT NULL DEFAULT false,
  translation_source text,
  source_confidence text,
  source_notes text,
  generation_meta jsonb,
  verified_at timestamp with time zone,
  verification_notes text,
  CONSTRAINT jewel_pkey PRIMARY KEY (id)
);
