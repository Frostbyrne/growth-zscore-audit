x <- readLines("/work/verification/r-zscorer/.lens.txt")
v <- as.numeric(x)
write.csv(data.frame(x=x, r=sprintf("%.1f", round(v, 1)), rp=sprintf("%.1f", round(v + 0.7, 1)), rm=sprintf("%.1f", round(v - 0.7, 1))), "/work/verification/r-zscorer/.rround.csv", row.names=FALSE)
