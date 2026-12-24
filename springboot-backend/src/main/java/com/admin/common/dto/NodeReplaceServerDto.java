package com.admin.common.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;

@Data
public class NodeReplaceServerDto {

    @NotNull(message = "节点ID不能为空")
    private Long id;

    @NotBlank(message = "新服务器IP不能为空")
    private String newServerIp;
}
