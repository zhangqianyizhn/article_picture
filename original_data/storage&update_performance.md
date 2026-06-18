# Storage and update performance

deepread

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|104.84|5.98|10.16|14.65|46.64|1.61|
|insert token/doc|139677|6130|5205|11799|19643|2476|
|delete time(s)/doc|0.0007|0.0002|0.0002|0.0002|0.0002|0.0001|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|2299|1102|827|1890|789|1087|
|ExternalMem. (MB)|410|80|27|290|17|84|

vikingrag

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|100.82|4.6|6.85|8.26|11.96|1.43|
|insert token/doc|469319|25615|18129|50246|58557|7428|
|delete time(s)/doc|0.0514|0.006|0.0063|0.0163|0.0139|0.004|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|240|224|214|240|213|223|
|ExternalMem. (MB)|258|74|12|220|16|84|

vikingrag-r

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|100.82|4.6|6.85|8.26|11.96|1.43|
|insert token/doc|469319|25615|18129|50246|58557|7428|
|delete time(s)/doc|0.0514|0.006|0.0063|0.0163|0.0139|0.004|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|240|224|214|240|213|223|
|ExternalMem. (MB)|310|288|1506|468|58|120|

vikingrag-rc

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|100.82|4.6|6.85|8.26|11.96|1.43|
|insert token/doc|469319|25615|18129|50246|58557|7428|
|delete time(s)/doc|0.0514|0.006|0.0063|0.0163|0.0139|0.004|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|240|224|214|240|213|223|
|ExternalMem. (MB)|310|288|1506|468|58|120|

kohaku

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|56.64|3.16|5.25|9.65|13.96|0.83|
|insert token/doc|165668|8124|6812|14099|22853|2965|
|delete time(s)/doc|5.1604|0.4121|0.4646|0.5729|1.7265|0.0958|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|907|916|977|911|934|929|
|ExternalMem. (MB)|2547|677|186|1961|365|591|

lightRAG

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|0.0|66.64|55.6|0.0|218.26|0.0|
|insert token/doc|0|75182|56107|0|186215|0|
|delete time(s)/doc|0.0|73.6904|18.8095|0.0|81.0588|0.0|
|delete token/doc|0|29874|7811|0|27136|0|
|Internal Mem. (MB)|0|780|777|0|777|0|
|ExternalMem. (MB)|0|1072|225|0|195|0|

hippoRAG2

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|0.0|81.1|66.46|0.0|144.62|0.0|
|insert token/doc|0|23924|18375|0|46511|8920|
|delete time(s)/doc|0.0|13.5979|2.1562|0.0|0.0224|0.0|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|0|3392|1961|0|1614|0|
|ExternalMem. (MB)|0|875|162|0|21|0|

langchain-sql-agent

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|27.4|0.0|0.0|0.01|0.03|0.0|
|insert token/doc|0|0|0|0|0|0|
|delete time(s)/doc|0.0087|0.0027|0.001|0.0012|0.0011|0.0023|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|642|643|642|642|643|643|
|ExternalMem. (MB)|85|15|2|61|4|17|

naiveRAG

||FinanceBench|QASPER|SyllabusQA|LegalBench-cuad|VersionRAG|HotpotQA|
|---|---|---|---|---|---|---|
|insert time(s)/doc|38.49|0.26|0.19|1.23|0.76|0.07|
|insert token/doc|104562|5368|3819|11621|13335|1444|
|delete time(s)/doc|0.6118|0.0913|0.0092|0.3198|0.0605|0.088|
|delete token/doc|0|0|0|0|0|0|
|Internal Mem. (MB)|475|297|269|381|281|307|
|ExternalMem. (MB)|180|32|5|113|18|31|

