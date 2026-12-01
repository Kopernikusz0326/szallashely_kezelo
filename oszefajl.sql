-- public.felhasznalok definition

-- Drop table

-- DROP TABLE public.felhasznalok;

CREATE TABLE public.felhasznalok (
	id serial4 NOT NULL,
	felhasznalonev varchar(50) NOT NULL,
	jelszo_hash text NOT NULL,
	jogosultsag varchar(20) NOT NULL,
	CONSTRAINT felhasznalok_felhasznalonev_key UNIQUE (felhasznalonev),
	CONSTRAINT felhasznalok_felhasznalonev_not_null NOT NULL felhasznalonev,
	CONSTRAINT felhasznalok_id_not_null NOT NULL id,
	CONSTRAINT felhasznalok_jelszo_hash_not_null NOT NULL jelszo_hash,
	CONSTRAINT felhasznalok_jogosultsag_check CHECK (((jogosultsag)::text = ANY ((ARRAY['admin'::character varying, 'felhasznalo'::character varying])::text[]))),
	CONSTRAINT felhasznalok_jogosultsag_not_null NOT NULL jogosultsag,
	CONSTRAINT felhasznalok_pkey PRIMARY KEY (id)
);


-- public.szallashelyek definition

-- Drop table

-- DROP TABLE public.szallashelyek;

CREATE TABLE public.szallashelyek (
	id serial4 NOT NULL,
	azonosito varchar(8) NOT NULL,
	fajta varchar(20) NOT NULL,
	iranyitoszam int4 NOT NULL,
	varos varchar(100) NOT NULL,
	utca varchar(100) NOT NULL,
	hazszam varchar(20) NOT NULL,
	tipus varchar(20) NOT NULL,
	CONSTRAINT szallashelyek_azonosito_key UNIQUE (azonosito),
	CONSTRAINT szallashelyek_azonosito_not_null NOT NULL azonosito,
	CONSTRAINT szallashelyek_fajta_check CHECK (((fajta)::text = ANY ((ARRAY['üzleti'::character varying, 'sport'::character varying, 'gyógy'::character varying, 'egyéb'::character varying])::text[]))),
	CONSTRAINT szallashelyek_fajta_not_null NOT NULL fajta,
	CONSTRAINT szallashelyek_hazszam_not_null NOT NULL hazszam,
	CONSTRAINT szallashelyek_id_not_null NOT NULL id,
	CONSTRAINT szallashelyek_iranyitoszam_check CHECK (((iranyitoszam >= 1000) AND (iranyitoszam <= 9999))),
	CONSTRAINT szallashelyek_iranyitoszam_not_null NOT NULL iranyitoszam,
	CONSTRAINT szallashelyek_pkey PRIMARY KEY (id),
	CONSTRAINT szallashelyek_tipus_check CHECK (((tipus)::text = ANY ((ARRAY['szálloda'::character varying, 'panzió'::character varying, 'camping'::character varying])::text[]))),
	CONSTRAINT szallashelyek_tipus_not_null NOT NULL tipus,
	CONSTRAINT szallashelyek_utca_not_null NOT NULL utca,
	CONSTRAINT szallashelyek_varos_not_null NOT NULL varos
);


-- public.ajanlatok definition

-- Drop table

-- DROP TABLE public.ajanlatok;

CREATE TABLE public.ajanlatok (
	id serial4 NOT NULL,
	szallashely_id int4 NOT NULL,
	kedvezmeny numeric(5, 2) NOT NULL,
	ervenyes_tol date NOT NULL,
	ervenyes_ig date NOT NULL,
	CONSTRAINT ajanlatok_check CHECK ((ervenyes_ig >= ervenyes_tol)),
	CONSTRAINT ajanlatok_ervenyes_ig_not_null NOT NULL ervenyes_ig,
	CONSTRAINT ajanlatok_ervenyes_tol_not_null NOT NULL ervenyes_tol,
	CONSTRAINT ajanlatok_id_not_null NOT NULL id,
	CONSTRAINT ajanlatok_kedvezmeny_check CHECK (((kedvezmeny > (0)::numeric) AND (kedvezmeny <= (100)::numeric))),
	CONSTRAINT ajanlatok_kedvezmeny_not_null NOT NULL kedvezmeny,
	CONSTRAINT ajanlatok_pkey PRIMARY KEY (id),
	CONSTRAINT ajanlatok_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT ajanlatok_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.szallashelyek(id) ON DELETE CASCADE
);


-- public.campingek definition

-- Drop table

-- DROP TABLE public.campingek;

CREATE TABLE public.campingek (
	szallashely_id int4 NOT NULL,
	vizparti bool NOT NULL,
	CONSTRAINT campingek_pkey PRIMARY KEY (szallashely_id),
	CONSTRAINT campingek_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT campingek_vizparti_not_null NOT NULL vizparti,
	CONSTRAINT campingek_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.szallashelyek(id) ON DELETE CASCADE
);


-- public.epitett_szallashelyek definition

-- Drop table

-- DROP TABLE public.epitett_szallashelyek;

CREATE TABLE public.epitett_szallashelyek (
	szallashely_id int4 NOT NULL,
	alap_szobaar numeric(10, 2) NOT NULL,
	csillagok int4 NOT NULL,
	CONSTRAINT epitett_szallashelyek_alap_szobaar_check CHECK ((alap_szobaar > (0)::numeric)),
	CONSTRAINT epitett_szallashelyek_alap_szobaar_not_null NOT NULL alap_szobaar,
	CONSTRAINT epitett_szallashelyek_csillagok_check CHECK (((csillagok >= 1) AND (csillagok <= 5))),
	CONSTRAINT epitett_szallashelyek_csillagok_not_null NOT NULL csillagok,
	CONSTRAINT epitett_szallashelyek_pkey PRIMARY KEY (szallashely_id),
	CONSTRAINT epitett_szallashelyek_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT epitett_szallashelyek_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.szallashelyek(id) ON DELETE CASCADE
);


-- public.foglalasok definition

-- Drop table

-- DROP TABLE public.foglalasok;

CREATE TABLE public.foglalasok (
	id serial4 NOT NULL,
	szallashely_id int4 NOT NULL,
	vendeg_neve varchar(100) NOT NULL,
	telefonszam varchar(30) NOT NULL,
	email varchar(150) NOT NULL,
	kezdet date NOT NULL,
	vege date NOT NULL,
	CONSTRAINT foglalasok_check CHECK ((vege > kezdet)),
	CONSTRAINT foglalasok_email_not_null NOT NULL email,
	CONSTRAINT foglalasok_id_not_null NOT NULL id,
	CONSTRAINT foglalasok_kezdet_not_null NOT NULL kezdet,
	CONSTRAINT foglalasok_pkey PRIMARY KEY (id),
	CONSTRAINT foglalasok_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT foglalasok_telefonszam_not_null NOT NULL telefonszam,
	CONSTRAINT foglalasok_vege_not_null NOT NULL vege,
	CONSTRAINT foglalasok_vendeg_neve_not_null NOT NULL vendeg_neve,
	CONSTRAINT foglalasok_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.szallashelyek(id) ON DELETE CASCADE
);


-- public.panzio definition

-- Drop table

-- DROP TABLE public.panzio;

CREATE TABLE public.panzio (
	szallashely_id int4 NOT NULL,
	reggeli bool NOT NULL,
	CONSTRAINT panziók_pkey PRIMARY KEY (szallashely_id),
	CONSTRAINT panziók_reggeli_not_null NOT NULL reggeli,
	CONSTRAINT panziók_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT panziók_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.epitett_szallashelyek(szallashely_id) ON DELETE CASCADE
);


-- public.szallodak definition

-- Drop table

-- DROP TABLE public.szallodak;

CREATE TABLE public.szallodak (
	szallashely_id int4 NOT NULL,
	wellness bool NOT NULL,
	CONSTRAINT szallodak_pkey PRIMARY KEY (szallashely_id),
	CONSTRAINT szallodak_szallashely_id_not_null NOT NULL szallashely_id,
	CONSTRAINT szallodak_wellness_not_null NOT NULL wellness,
	CONSTRAINT szallodak_szallashely_id_fkey FOREIGN KEY (szallashely_id) REFERENCES public.epitett_szallashelyek(szallashely_id) ON DELETE CASCADE
);