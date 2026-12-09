-- GoogleSQL template: inspect current schema/table freshness FIRST.
-- Metadata only: documented claims_localized is US-only; never use for CN claim verification.
-- DRY RUN, check remaining free quota, apply maximum_bytes_billed before execution.
-- Use authorized, nonconfidential synonyms; edit @term and @ipc_prefix parameters.
-- No status exclusion, family collapse, or LIMIT. Use bounded term/date batches as needed.
SELECT
  publication_number AS publication_id,
  application_number AS application_id,
  country_code AS country,
  CASE application_kind WHEN 'A' THEN 'invention' WHEN 'U' THEN 'utility_model' END AS patent_type,
  kind_code AS version,
  family_id,
  publication_date,
  ARRAY(SELECT i.code FROM UNNEST(ipc) AS i) AS ipc,
  COALESCE((SELECT t.text FROM UNNEST(title_localized) t WHERE t.language='zh' LIMIT 1),
           (SELECT t.text FROM UNNEST(title_localized) t LIMIT 1),'') AS title,
  COALESCE((SELECT a.text FROM UNNEST(abstract_localized) a WHERE a.language='zh' LIMIT 1),
           (SELECT a.text FROM UNNEST(abstract_localized) a LIMIT 1),'') AS abstract,
  'Google Patents Public Data (metadata only)' AS source,
  CONCAT('BigQuery:patents-public-data.patents.publications:',publication_number) AS source_ref
FROM `patents-public-data.patents.publications`
WHERE country_code='CN' AND application_kind IN ('A','U')
AND (
  EXISTS (SELECT 1 FROM UNNEST(title_localized) t WHERE STRPOS(LOWER(t.text),LOWER(@term))>0)
  OR EXISTS (SELECT 1 FROM UNNEST(abstract_localized) a WHERE STRPOS(LOWER(a.text),LOWER(@term))>0)
  OR (@ipc_prefix!='' AND EXISTS (SELECT 1 FROM UNNEST(ipc) i WHERE STARTS_WITH(i.code,@ipc_prefix)))
);
-- Independently audit unknown application_kind, historic kinds, known items, absent abstracts.
