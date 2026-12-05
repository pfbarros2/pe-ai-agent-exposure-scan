# Fictional infrastructure for the demo. Remediated version.
resource "aws_security_group_rule" "ssh_office_only" {
  type              = "ingress"
  from_port         = 22
  to_port           = 22
  protocol          = "tcp"
  cidr_blocks       = ["10.20.0.0/16"]
  security_group_id = "sg-demo"
}

resource "aws_s3_bucket" "exports" {
  bucket = "tallybridge-demo-exports"
  acl    = "private"
}

resource "aws_db_instance" "reporting" {
  identifier          = "tb-reporting"
  engine              = "postgres"
  instance_class      = "db.t3.micro"
  publicly_accessible = false
  storage_encrypted   = true
}
