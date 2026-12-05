# Fictional infrastructure for the demo. Deliberately flawed.
resource "aws_security_group_rule" "ssh_open" {
  type              = "ingress"
  from_port         = 22
  to_port           = 22
  protocol          = "tcp"
  cidr_blocks       = ["0.0.0.0/0"]
  security_group_id = "sg-demo"
}

resource "aws_s3_bucket" "exports" {
  bucket = "tallybridge-demo-exports"
  acl    = "public-read"
}

resource "aws_db_instance" "reporting" {
  identifier          = "tb-reporting"
  engine              = "postgres"
  instance_class      = "db.t3.micro"
  publicly_accessible = true
  storage_encrypted   = false
}
