library(ggplot2); library(data.table); library(scales)
M <- fread("summary.csv")[type == "agent" & bin != "all" & bin != "0"]
M[, bin := factor(bin, levels = c("1-10", "11-100", "101-1000", "1001+"))]
M[, alpha := factor(alpha, levels = c("0.05", "random", "0.95"))]
M[, theta := factor(theta, levels = c("theta 50", "theta 1e6"))]
save4 <- function(p, name, w = 8, h = 4) {
  ggsave(paste0(name, ".png"), p, width = w, height = h, dpi = 300); ggsave(paste0(name, ".pdf"), p, width = w, height = h)
  ggsave(paste0(name, ".eps"), p, width = w, height = h, device = "eps"); ggsave(paste0(name, "_cairo.eps"), p, width = w, height = h, device = cairo_ps)
}
base <- theme_bw(base_size = 11) + theme(legend.position = "bottom", panel.grid.minor = element_blank())
p <- ggplot(M, aes(bin, ratio_p030T_median, colour = alpha, group = alpha)) + geom_hline(yintercept = 1, linetype = 2) +
  geom_line() + geom_point() + geom_errorbar(aes(ymin = ratio_p030T_min, ymax = ratio_p030T_max), width = .15) +
  facet_wrap(~theta) + scale_y_log10(labels = label_number(accuracy = 1)) + scale_colour_brewer(palette = "Dark2") +
  labs(x = "in-degree", y = "030T participation, observed / null", title = "Transitive closure above the null, agent nodes",
       caption = "Point: median of 3 replicates. Bar: minimum to maximum.") + base
save4(p, "ratio_030T_agents")
L <- rbind(M[, .(bin, alpha, theta, source = "observed", v = closed_cocit_obs_median, lo = closed_cocit_obs_min, hi = closed_cocit_obs_max)], M[, .(bin, alpha, theta, source = "null", v = closed_cocit_null_median, lo = closed_cocit_null_min, hi = closed_cocit_null_max)])
L[, source := factor(source, levels = c("observed", "null"))]
q <- ggplot(L, aes(bin, v, colour = alpha, linetype = source, group = interaction(alpha, source))) + geom_line() + geom_point() + geom_errorbar(aes(ymin = lo, ymax = hi), width = .15, linetype = 1) +
  facet_wrap(~theta) + scale_y_log10(labels = label_percent(accuracy = 0.01, drop0trailing = TRUE)) + scale_colour_brewer(palette = "Dark2") +
  labs(x = "in-degree", y = "closed share of co-cited pairs", title = "Closed co-cited pairs, agent nodes",
       caption = "Point: median of 3 replicates. Bar: minimum to maximum.") + base
save4(q, "closed_cocit_agents")
