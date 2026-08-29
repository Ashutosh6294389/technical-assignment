-- ============================================================================
-- queries.sql — SQL and Database (Question 2)
--
-- Target database : Rfam public MySQL database
-- Connection       : mysql --user rfamro --host mysql-rfam-public.ebi.ac.uk
--                          --port 4497 --database Rfam
--
-- Relevant tables used below:
--   taxonomy       : NCBI taxonomy entries (ncbi_id, species, tax_string, ...)
--   rfamseq        : analysed sequences (rfamseq_acc, ncbi_id, length, ...)
--   family         : Rfam families (rfam_acc, rfam_id, description, ...)
--   full_region    : sequence regions annotated with a family
--                     (rfam_acc, rfamseq_acc, seq_start, seq_end, ...)
-- ============================================================================


-- ----------------------------------------------------------------------------
-- A. How many types (species) of Acacia plants are present in the taxonomy
--    table?
--
--    The `species` column stores the scientific name as "Genus species...",
--    so every Acacia entry starts with "Acacia ". Matching on that prefix
--    (rather than a bare LIKE '%Acacia%') avoids accidentally counting
--    unrelated names that merely contain the substring "Acacia" elsewhere.
--    DISTINCT guards against the same species name appearing more than once.
-- ----------------------------------------------------------------------------
SELECT COUNT(DISTINCT species) AS acacia_species_count
FROM taxonomy
WHERE species LIKE 'Acacia %';


-- ----------------------------------------------------------------------------
-- B. Which type of wheat has the longest DNA sequence?
--
--    Wheat belongs to the genus Triticum, so we join rfamseq (which stores
--    each sequence's length and its NCBI taxonomy id) to taxonomy (which
--    stores the species name for that id), filter to Triticum species, and
--    take the single longest sequence.
-- ----------------------------------------------------------------------------
SELECT
    tx.species       AS wheat_type,
    rs.length        AS dna_sequence_length
FROM rfamseq AS rs
JOIN taxonomy AS tx
    ON rs.ncbi_id = tx.ncbi_id
WHERE tx.species LIKE 'Triticum%'
ORDER BY rs.length DESC
LIMIT 1;


-- ----------------------------------------------------------------------------
-- C. Family name, family accession, and maximum DNA sequence length for
--    families whose maximum sequence length exceeds 1,000,000.
--
--    Results must be sorted by DNA sequence length (descending) and
--    paginated at 15 rows per page, returning page 9 (rows 121-135).
--    LIMIT 15 OFFSET 120 implements that: OFFSET skips the first
--    (page - 1) * page_size = 8 * 15 = 120 rows, and LIMIT then takes
--    the next 15.
--
--    "DNA sequence length" for a family is taken as the length of the
--    longest sequence (from rfamseq) among the regions annotated to that
--    family in full_region.
-- ----------------------------------------------------------------------------
SELECT
    f.rfam_acc                 AS family_accession,
    f.rfam_id                  AS family_name,
    MAX(rs.length)              AS max_dna_sequence_length
FROM full_region AS fr
JOIN rfamseq AS rs
    ON fr.rfamseq_acc = rs.rfamseq_acc
JOIN family AS f
    ON fr.rfam_acc = f.rfam_acc
GROUP BY f.rfam_acc, f.rfam_id
HAVING MAX(rs.length) > 1000000
ORDER BY max_dna_sequence_length DESC
LIMIT 15 OFFSET 120;
