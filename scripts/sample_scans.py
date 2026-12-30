"""21대 원본 이미지 대조 표본 추출 (재현용). 판독방식='자동'(기계 판독) 투표구에서 시드 고정 무작위 8개."""
import sys, pandas as pd
k = pd.read_csv(sys.argv[1])  # corrected_data/k21_precinct_classified_recheck.csv
k = k[~k["구분"].astype(str).str.startswith("제외") & (k["판독방식"] == "자동")]
print(k.sample(8, random_state=20261230)[["시도명", "구시군명", "읍면동명", "투표구명", "구분", "PDF쪽",
      "분류_이재명", "분류_김문수", "재확인_이재명", "재확인_김문수"]].to_string())
