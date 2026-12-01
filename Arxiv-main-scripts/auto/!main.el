(TeX-add-style-hook
 "!main"
 (lambda ()
   (TeX-add-to-alist 'LaTeX-provided-package-options
                     '(("geometry" "a4paper" "total={6in, 8in}")))
   (add-to-list 'LaTeX-verbatim-environments-local "lstlisting")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "lstinline")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "href")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperref")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperimage")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "hyperbaseurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "nolinkurl")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "url")
   (add-to-list 'LaTeX-verbatim-macros-with-braces-local "path")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "lstinline")
   (add-to-list 'LaTeX-verbatim-macros-with-delims-local "path")
   (TeX-run-style-hooks
    "latex2e"
    "article"
    "art10"
    "microtype"
    "graphicx"
    "subfigure"
    "booktabs"
    "xcolor"
    "hyperref"
    "auxiliary"
    "privacy"
    "geometry")
   (TeX-add-symbols
    "theHalgorithm"
    "ag"
    "pd")
   (LaTeX-add-labels
    "S:Intro"
    "bary_problem"
    "sec:problem"
    "WassDis"
    "w_barycenter"
    "eq:DecDistrPreProb"
    "consensus_problem2"
    "eq:DualPr"
    "Lm:dual_obj_properties"
    "eq:DualObjGrad"
    "sec:stoch_prob"
    "S:stoch_prob_setup"
    "eq:nfLipDef"
    "eq:vp_def"
    "Alg:APDSGD"
    "eq:PDalpQuadEq"
    "eq:PDlambdakp1Def"
    "eq:PDzetakp1Def"
    "eq:PDetakp1Def"
    "eq:xhat_def"
    "Th:APDSGD_conv"
    "eq:APDSGD_conv_rate"
    "sec:stoch_mirror_desc"
    "Alg:SMD"
    "alg:SMDlam"
    "alg:SMDlam_average"
    "Th:PDSMD_precision_cert"
    "Alg:SPDMD"
    "Th:convergence_mirror"
    "eq:PDSMD_conv_rate"
    "sec:GenAlgApplication"
    "Lm:Variance of batched quantized SGD"
    "eq:StochGradDoubleBatch"
    "eq:expected value"
    "eq:varianceQAPDSGD"
    "alg:main"
    "sec:priv_analysis"
    "eq:Concentration of the double batch"
    "eq:Concentration of the double batch APDSGD"
    "eq:Comparison by image"
    "sec:conclusion"
    "supp:precision_cert_SMD_proof"
    "lm:primaldualineqforlinearpart"
    "eq:proof_st_3"
    "eq:iterate_ubound"
    "eq:expec_min"
    "eq:func_mathExp"
    "eq:primdual_ubound"
    "eq:func_math_fin"
    "eq:weak_dual"
    "eq:MathIneq"
    "Lm:dual_obj_properties2"
    "variance of stochastic gradient"
    "sec:Proof QSPDMD complexity"
    "eq:Concentration bound"
    "eq:sensitivity"
    "sec:discrete laplace")
   (LaTeX-add-bibliographies
    "wass"
    "PD_references"
    "time_varying"
    "privacy"))
 :latex)

