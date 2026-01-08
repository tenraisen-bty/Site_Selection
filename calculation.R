required_packages <- c("dplyr", "readxl", "writexl", "readr", "stringr", "tidyselect")
new_packages <- required_packages[!(required_packages %in% installed.packages()[,"Package"])]
if(length(new_packages)) {
  cat(">> Missing R packages are being installed...\n")
  install.packages(new_packages, repos = "http://cran.us.r-project.org")
}
library(dplyr)
library(readxl)
library(writexl)
library(readr)
library(stringr)
library(tidyselect)

# --- ADIM 1: city.R ÇALIŞTIR ---
cat(">> [calculation.R] Starting...\n")
if(!file.exists("city.R")) stop("Error: 'city.R' couldn't found!")
source("city.R") 

# --- ARGÜMANLARI AL ---
args <- commandArgs(trailingOnly = TRUE)
if(length(args) < 3) stop("Lack of argument! Please run it in Phyton.")

user_filepath <- args[1]
params_filepath <- args[2]
klasor_adi <- args[3]

# --- ADIM 2: DOSYALARI OKU ---
cat(">> Dosyalar okunuyor...\n")
if(!file.exists(user_filepath)) stop("Excel dosyasi yok.")

main_df <- read_excel(user_filepath)
params_df <- read_csv(params_filepath, show_col_types = FALSE)

# Şehir Temizliği
colnames(main_df)[1] <- "Cities"
main_df$Join_Key <- clean_cities(main_df$Cities)

# --- ADIM 3: DİNAMİK SKORLAMA ---
# Sadece Join_Key ve hesaplanan puanı tutacağız, şehir ismini city.R'dan alacağız.
processed_df <- main_df %>% select(Join_Key)
processed_df$Total_Factor_Score <- 0 

if(nrow(params_df) > 0) {
  for(i in seq_len(nrow(params_df))) {
    
    col <- params_df$col_name[i]
    yon <- params_df$preference[i]
    w   <- as.numeric(params_df$weight[i])
    
    if(!col %in% colnames(main_df)) next
    
    vals <- main_df[[col]]
    if(!is.numeric(vals)) next
    
    MAX_V <- max(vals, na.rm=T)
    MIN_V <- min(vals, na.rm=T)
    
    if(str_detect(yon, "Min")) { 
      vals[is.na(vals)] <- MAX_V
      if((MAX_V - MIN_V) == 0) norm_val <- 0
      else norm_val <- ((MAX_V - vals) / (MAX_V - MIN_V))
    } else { 
      vals[is.na(vals)] <- MIN_V
      if((MAX_V - MIN_V) == 0) norm_val <- 0
      else norm_val <- ((vals - MIN_V) / (MAX_V - MIN_V))
    }
    
    weighted_score <- norm_val * w
    processed_df$Total_Factor_Score <- processed_df$Total_Factor_Score + weighted_score
  }
}

# --- ADIM 4: MESAFE İLE BİRLEŞTİRME ---
if(!exists("icrfp_df")) stop("Error: Distance Points (icrfp_df) couldn't be created.")

final_results <- icrfp_df %>%
  # Mesafe tablosuna (Sol) kullanıcı verilerini (Sağ) ekliyoruz
  left_join(processed_df, by = "Join_Key") %>%
  
  # Faktör puanı eksikse 0 yap
  mutate(Total_Factor_Score = coalesce(Total_Factor_Score, 0)) %>%
  
  # FİNAL FORMÜL
  mutate(Final_Raw = Ortalama_Mesafe_Puani * Total_Factor_Score) %>%
  
  # 0-100 Skalasına Çevir
  mutate(across(Final_Raw, ~ {
    MAX_F = max(., na.rm = TRUE)
    MIN_F = min(., na.rm = TRUE)
    if((MAX_F - MIN_F) == 0) 0 else ((. - MIN_F) / (MAX_F - MIN_F)) * 100
  }, .names = "Final_Score")) %>%
  
  # Sütun Seçimi (Cities sütunu icrfp_df'den geldiği için garantidir)
  select(Cities, Final_Score) %>%
  arrange(desc(Final_Score))

# --- KAYDET ---
# --- KAYDET (İSİMLENDİRME GÜNCELLENDİ) ---
if (!dir.exists(klasor_adi)) dir.create(klasor_adi)

# 1. Dosya ismini yoldan ayır (C:/Users/Veri.xlsx -> Veri.xlsx)
dosya_ismi_tam <- basename(user_filepath)

# 2. Uzantıyı sil (Veri.xlsx -> Veri)
dosya_ismi_saf <- tools::file_path_sans_ext(dosya_ismi_tam)

# 3. Yeni isim oluştur (Veri_results.xlsx)
yeni_dosya_ismi <- paste0(dosya_ismi_saf, "_results.xlsx")

# 4. Tam yolu birleştir
out_file <- file.path(klasor_adi, yeni_dosya_ismi)

write_xlsx(final_results, out_file)
cat(">> Process completed successfully! File:", out_file)
