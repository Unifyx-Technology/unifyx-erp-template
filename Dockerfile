# 工程验证专用。产品组件在各自的构建上下文中选择基础镜像。
FROM python:3.13-slim AS erp-contract
WORKDIR /checks
COPY erp/tests/reference.py erp/tests/test_shipment.py ./erp/tests/
USER 65532:65532
CMD ["python", "-B", "-m", "unittest", "-v", "erp.tests.test_shipment"]
